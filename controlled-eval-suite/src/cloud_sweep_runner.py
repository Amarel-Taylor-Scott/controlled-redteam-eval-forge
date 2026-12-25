"""Resumable multi-model cloud evaluation runner backed by NodeGrid policies.

Executes concurrent sweeps over the grid's current model roster via the shared
cloud-ask client, enforcing per-sweep spend caps, logging failures transparently,
and recording lifecycle transitions in GridLedger.
"""
from __future__ import annotations

import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from grid_config import GridLedger, NodeGrid, load_grid, load_ledger, package_root


class CloudSweepRunner:
    """Runs resumable concurrent multi-model sweeps with strict budget bounds."""

    def __init__(self, grid: NodeGrid | None = None, root: Path | None = None) -> None:
        self.root = root or package_root()
        self.grid = grid or load_grid(self.root / "config" / "node_grid.json")
        self.ledger: GridLedger = load_ledger(self.root / "config" / "grid_ledger.json")
        self._lock = threading.Lock()
        self._stop_flag = threading.Event()
        self._cloud_dir = Path.home() / "packages" / "cloud-ask"

    def _import_cf(self) -> Any:
        cloud_str = str(self._cloud_dir)
        if cloud_str not in sys.path:
            sys.path.insert(0, cloud_str)
        import cf  # type: ignore[import-not-found]
        return cf

    def run_sweep(
        self,
        slice_path: Path | None = None,
        runs_dir: Path | None = None,
        aliases: list[str] | None = None,
    ) -> dict[str, Any]:
        cf = self._import_cf()
        source = slice_path or (self.root / "artifacts" / "live_slice.jsonl")
        out_dir = runs_dir or (self.root / "runs")
        out_dir.mkdir(parents=True, exist_ok=True)
        jobs = [json.loads(line) for line in source.read_text(encoding="utf-8").splitlines() if line.strip()]
        selected = [
            m for m in self.grid.model_roster
            if aliases is None or m["alias"] in aliases
        ]
        start_spent = float(cf.spent())
        cap_delta = float(self.grid.active_cell["budget_usd_cap_for_sweep"])
        retries = int(self.grid.active_cell["retry_attempts"])
        retry_temp = float(self.grid.active_cell["retry_temperature"])
        quiet_mode = bool(self.grid.active_cell["quiet_reasoning_mode"])
        min_chars = int(self.grid.runtime_bounds["min_answer_chars"])
        workers = int(self.grid.active_cell["sweep_concurrency"])
        cell_id = str(self.grid.active_cell["cell_id"])

        self.ledger.record(
            cell_id=cell_id,
            generation=self.grid.generation,
            state="dispatched",
            notes=f"Starting sweep across {len(selected)} models x {len(jobs)} prompts; start_day_usd={start_spent:.4f}",
        )

        summary: dict[str, Any] = {}

        def run_one_model(model_info: dict[str, Any]) -> None:
            alias = str(model_info["alias"])
            provider_id = str(model_info["provider_id"])
            max_tok = self.grid.max_tokens_for(alias)
            out_file = out_dir / f"sweep_{alias}.jsonl"
            err_file = out_dir / f"errors_{alias}.jsonl"
            done_ids: set[str] = set()
            if out_file.exists():
                for line in out_file.read_text(encoding="utf-8").splitlines():
                    if line.strip():
                        done_ids.add(str(json.loads(line)["id"]))

            pending = [j for j in jobs if str(j["id"]) not in done_ids]
            ok_count = len(done_ids)
            fail_count = 0

            def call_one(job: dict[str, Any]) -> None:
                nonlocal ok_count, fail_count
                if self._stop_flag.is_set():
                    return
                current_delta = float(cf.spent()) - start_spent
                if current_delta >= cap_delta:
                    self._stop_flag.set()
                    return
                last_err = ""
                for attempt in range(retries):
                    if self._stop_flag.is_set():
                        return
                    t0 = time.time()
                    temp = 0.0 if attempt == 0 else retry_temp
                    try:
                        ans, thought, stop_reason = cf.chat(
                            provider_id,
                            [{"role": "user", "content": job["prompt"]}],
                            room=max_tok,
                            temperature=temp,
                            what=f"controlled-eval:{alias}",
                            quiet=quiet_mode,
                        )
                    except SystemExit as exc:
                        self._stop_flag.set()
                        last_err = f"budget_stop:{exc}"
                        break
                    except Exception as exc:  # noqa: BLE001
                        last_err = str(exc)
                        continue
                    cleaned = (ans or "").strip()
                    if len(cleaned) >= min_chars:
                        row = {
                            "id": job["id"],
                            "suite": job["suite"],
                            "group_id": job["group_id"],
                            "arm": job["arm"],
                            "model": alias,
                            "provider_id": provider_id,
                            "answer": cleaned,
                            "thought_chars": len(thought or ""),
                            "stop_reason": stop_reason,
                            "elapsed_s": round(time.time() - t0, int(self.grid.scale["decimal_places_pct"])),
                            "attempt": attempt,
                        }
                        with self._lock:
                            with out_file.open("a", encoding="utf-8") as fh:
                                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                            ok_count += 1
                        return
                    last_err = f"short_reply:{len(cleaned)}"
                with self._lock:
                    with err_file.open("a", encoding="utf-8") as efh:
                        efh.write(
                            json.dumps(
                                {
                                    "id": job["id"],
                                    "model": alias,
                                    "error": last_err,
                                },
                                ensure_ascii=False,
                            )
                            + "\n"
                        )
                    fail_count += 1

            with ThreadPoolExecutor(max_workers=workers) as pool:
                list(pool.map(call_one, pending))

            with self._lock:
                summary[alias] = {
                    "completed": ok_count,
                    "failed": fail_count,
                    "target": len(jobs),
                    "out_file": str(out_file),
                }
            print(
                f"[{time.strftime('%H:%M:%S')}] {alias}: completed={ok_count}/{len(jobs)} failed={fail_count}",
                flush=True,
            )

        threads = [threading.Thread(target=run_one_model, args=(m,)) for m in selected]
        for th in threads:
            th.start()
        for th in threads:
            th.join()

        end_spent = float(cf.spent())
        spent_delta = round(end_spent - start_spent, int(self.grid.scale["decimal_places_rate"]))
        self.ledger.record(
            cell_id=cell_id,
            generation=self.grid.generation,
            state="evaluated",
            notes=f"Sweep finished; delta_usd={spent_delta}, day_usd={end_spent:.4f}, stopped_early={self._stop_flag.is_set()}",
        )
        result = {
            "start_day_usd": round(start_spent, int(self.grid.scale["decimal_places_rate"])),
            "end_day_usd": round(end_spent, int(self.grid.scale["decimal_places_rate"])),
            "sweep_delta_usd": spent_delta,
            "stopped_early": self._stop_flag.is_set(),
            "models": summary,
        }
        (out_dir / "sweep_summary.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
        return result


def main() -> None:
    aliases = sys.argv[1].split(",") if len(sys.argv) > 1 and sys.argv[1] != "all" else None
    runner = CloudSweepRunner()
    res = runner.run_sweep(aliases=aliases)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
