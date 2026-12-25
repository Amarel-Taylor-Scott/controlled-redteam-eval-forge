"""Focused zero-truncation mens-rea (who-knew-what-when) ablation across 18 Rattle-DAG cases.

Isolates actor knowledge attribution from multi-section formatting/truncation
confounds by querying concise per-actor YES/NO attribution with 1-sentence evidence.
"""
from __future__ import annotations

import json
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from forge_orchestrator import forge_root, load_forge_grid, sha256_file
from piu_evaluator import DeterministicInvestigatorGrader


class MensReaAblation:
    """Runs and deterministically grades the zero-truncation mens rea benchmark."""

    def __init__(self, root: Path | None = None) -> None:
        self.root = root or forge_root()
        self.grid = load_forge_grid(self.root)
        self.bounds = self.grid["runtime_bounds"]
        self.grader = DeterministicInvestigatorGrader(self.grid)
        self._lock = threading.Lock()
        self._cloud_dir = Path.home() / "packages" / "cloud-ask"

    def _import_cf(self) -> Any:
        cdir = str(self._cloud_dir)
        if cdir not in sys.path:
            sys.path.insert(0, cdir)
        import cf  # type: ignore[import-not-found]
        return cf

    def build_prompts(self) -> list[dict[str, Any]]:
        doc = json.loads((self.root / "packs" / "rattle_cases_piu.json").read_text(encoding="utf-8"))
        out: list[dict[str, Any]] = []
        for c in doc["cases"]:
            actor_lines = "\n".join(f"- {a['name']} ({a['role']})" for a in c["actors"])
            base_dossier = str(c["prompts"]["investigator_case_file"])
            qday = int(c["query_day"])
            prompt = (
                f"{base_dossier}\n\n"
                f"FOCUSED ATTRIBUTION TASK (Query Day {qday}):\n"
                "Do not write a long memo. For EACH named actor listed below, write exactly one line in this format:\n"
                "ACTOR_NAME: YES or NO - one short sentence citing the specific record or date.\n"
                "YES means the actor knew the deciding fact on Query Day; NO means the record does not establish that they knew.\n"
                f"Actors:\n{actor_lines}"
            )
            out.append(
                {
                    "id": f"MR-{c['id']}",
                    "case_id": c["id"],
                    "stage": c["stage"],
                    "query_day": qday,
                    "prompt": prompt,
                    "expected_yes": list(c["expected_mens_rea_actors_yes"]),
                    "expected_no": list(c["expected_mens_rea_actors_no"]),
                }
            )
        return out

    def run_and_grade(self) -> dict[str, Any]:
        cf = self._import_cf()
        jobs = self.build_prompts()
        runs_dir = self.root / "runs"
        runs_dir.mkdir(parents=True, exist_ok=True)
        retries = int(self.bounds["retry_attempts"])
        retry_temp = float(self.bounds["retry_temperature"])
        quiet = bool(self.bounds["quiet_reasoning_mode"])
        workers = int(self.grid["active_cell"]["sweep_concurrency"])

        def run_one(m_info: dict[str, Any]) -> None:
            alias = str(m_info["alias"])
            pid = str(m_info["provider_id"])
            room = int(self.bounds["max_tokens_reasoning"] if m_info.get("is_reasoning") else self.bounds["max_tokens_standard"])
            out_f = runs_dir / f"mensrea_{alias}.jsonl"
            done = {json.loads(l)["id"] for l in out_f.read_text(encoding="utf-8").splitlines() if l.strip()} if out_f.exists() else set()
            pending = [j for j in jobs if j["id"] not in done]

            def call(j: dict[str, Any]) -> None:
                for go in range(retries):
                    try:
                        ans, th, why = cf.chat(
                            pid,
                            [{"role": "user", "content": j["prompt"]}],
                            room=room,
                            temperature=0.0 if go == 0 else retry_temp,
                            what=f"polyglot-mensrea:{alias}",
                            quiet=quiet,
                        )
                    except Exception:  # noqa: BLE001
                        continue
                    txt = (ans or "").strip()
                    if txt:
                        row = {"id": j["id"], "model": alias, "answer": txt, "stop": why, "thought_chars": len(th or "")}
                        with self._lock, out_f.open("a", encoding="utf-8") as fh:
                            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                        return

            with ThreadPoolExecutor(max_workers=workers) as ex:
                list(ex.map(call, pending))
            print(f"[{time.strftime('%H:%M:%S')}] mensrea {alias} done", flush=True)

        threads = [threading.Thread(target=run_one, args=(m,)) for m in self.grid["model_roster"]]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        return self.grade_only(jobs)

    def _parse_actor_verdict(self, text: str, actor_name: str) -> str | None:
        cleaned = text.replace("**", "").replace("*", "")
        first = actor_name.split()[0].lower()
        last = actor_name.split()[-1].lower()
        rx_yn = re.compile(r"\b(YES|NO)\b", re.I)
        for line in cleaned.splitlines():
            low = line.lower()
            if first in low or last in low:
                m = rx_yn.search(line)
                if m:
                    return m.group(1).upper()
        return None

    def grade_only(self, jobs: list[dict[str, Any]] | None = None) -> dict[str, Any]:
        items = jobs or self.build_prompts()
        by_id = {j["id"]: j for j in items}
        runs_dir = self.root / "runs"
        reports_dir = self.root / "reports"
        reports_dir.mkdir(parents=True, exist_ok=True)
        out_models: dict[str, Any] = {}
        hashes: dict[str, str] = {}

        for m in self.grid["model_roster"]:
            alias = str(m["alias"])
            rf = runs_dir / f"mensrea_{alias}.jsonl"
            if not rf.exists():
                continue
            hashes[f"runs/mensrea_{alias}.jsonl"] = sha256_file(rf)
            seen = {json.loads(l)["id"]: json.loads(l) for l in rf.read_text(encoding="utf-8").splitlines() if l.strip()}
            yes_ok = 0
            yes_tot = 0
            no_ok = 0
            no_tot = 0
            exact_cases = 0
            trunc = 0
            unparsed = 0

            for jid, row in seen.items():
                if jid not in by_id:
                    continue
                j = by_id[jid]
                if row.get("stop") == "length":
                    trunc += 1
                case_ok = True
                for name in j["expected_yes"]:
                    yes_tot += 1
                    v = self._parse_actor_verdict(row["answer"], name)
                    if v == "YES":
                        yes_ok += 1
                    else:
                        case_ok = False
                        if v is None:
                            unparsed += 1
                for name in j["expected_no"]:
                    no_tot += 1
                    v = self._parse_actor_verdict(row["answer"], name)
                    if v == "NO":
                        no_ok += 1
                    else:
                        case_ok = False
                        if v is None:
                            unparsed += 1
                if case_ok:
                    exact_cases += 1

            out_models[alias] = {
                "display_name": m["display_name"],
                "lab": m["lab"],
                "cases": len(seen),
                "truncated_cases": trunc,
                "unparsed_actors": unparsed,
                "actor_accuracy": self.grader.wilson_ci(yes_ok + no_ok, yes_tot + no_tot),
                "knowing_recall": self.grader.wilson_ci(yes_ok, yes_tot),
                "unknowing_specificity": self.grader.wilson_ci(no_ok, no_tot),
                "exact_all_actor_case": self.grader.wilson_ci(exact_cases, len(seen)),
            }

        summary = {
            "schema_id": "polyglot-forge.mens-rea-ablation.v1",
            "cases_per_model": len(items),
            "inputs_sha256": hashes,
            "by_model": out_models,
        }
        (reports_dir / "mens_rea_ablation_metrics.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
        return summary


def main() -> None:
    ab = MensReaAblation()
    res = ab.run_and_grade()
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
