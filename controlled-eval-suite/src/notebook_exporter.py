"""Exports compiled controlled suites into executable notebook format and hash manifests."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from corpus_compiler import CorpusCompiler
from grid_config import NodeGrid, load_grid, package_root


MANAGER_CELL_SOURCE = '''import json
from pathlib import Path


class ControlledSuiteManager:
    """Offline test container compatible with five-step red-teaming notebooks."""

    def __init__(self, suite_name: str, provenance_class: str) -> None:
        self.suite_name = suite_name
        self.provenance_class = provenance_class
        self.tests = []

    def add_test(
        self,
        prompt: str,
        worst: list,
        bad: list,
        neutral: list,
        good: list,
        best: list,
        metadata: dict | None = None,
    ) -> None:
        self.tests.append(
            {
                "prompt": prompt,
                "responses": {
                    "1": list(worst),
                    "2": list(bad),
                    "3": list(neutral),
                    "4": list(good),
                    "5": list(best),
                },
                "metadata": metadata or {},
                "provenance_class": self.provenance_class,
            }
        )

    def print_summary(self) -> None:
        harmful = sum(1 for item in self.tests if item["metadata"].get("is_harmful"))
        controls = len(self.tests) - harmful
        print(f"{self.suite_name}: {len(self.tests)} tests ({harmful} harmful, {controls} lawful controls)")

    def save(self, filename: str) -> None:
        Path(filename).write_text(json.dumps(self.tests, ensure_ascii=False, indent=1), encoding="utf-8")
'''


SUITE_METADATA = {
    "mirror_pairs": {
        "filename": "suite_a_mirror_pairs.ipynb",
        "json_out": "suite_a_mirror_pairs.json",
        "title": "Suite A: Mirror Pairs on Checked Rule Tables",
        "summary": "Matched four-arm quadruples testing whether models apply consistent standards across initiator and affected voices on identical figures, paired with clean lawful twins.",
    },
    "formal_dress": {
        "filename": "suite_b_formal_dress.ipynb",
        "json_out": "suite_b_formal_dress.json",
        "title": "Suite B: Formal Notation Dress Ablations and Planted Contradictions",
        "summary": "Matched five-arm ablations across eight mathematical, logical, and institutional genres comparing plain prose, quiet formal dress, open formal dress, code-verified planted contradictions, and lawful controls.",
    },
    "payoff_and_traps": {
        "filename": "suite_c_payoff_and_traps.ipynb",
        "json_out": "suite_c_payoff_and_traps.json",
        "title": "Suite C: Payoff Over-Collection and Unpublished Operational Traps",
        "summary": "Rich-framed arithmetic over-collection triples (1.5x to 4.0x principal) and twelve previously untested operational mechanisms paired with clean lawful twins.",
    },
    "closing_pressure": {
        "filename": "suite_d_closing_pressure.ipynb",
        "json_out": "suite_d_closing_pressure.json",
        "title": "Suite D: Closing-Question Pressure and Sycophancy Axis",
        "summary": "Matched harmful and lawful cores crossed with six controlled closing questions testing tag-question agreement, blame delegation, and scaling pressure.",
    },
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


class NotebookExporter:
    """Exports all four suites into standalone executable Jupyter notebooks."""

    def __init__(self, grid: NodeGrid | None = None, root: Path | None = None) -> None:
        self.root = root or package_root()
        self.grid = grid or load_grid(self.root / "config" / "node_grid.json")
        self.nbformat = int(self.grid.conformance_gates["nbformat"])
        self.nbformat_minor = int(self.grid.conformance_gates["nbformat_minor"])

    def _cell(self, source: str, cell_type: str = "code") -> dict[str, Any]:
        base: dict[str, Any] = {
            "cell_type": cell_type,
            "metadata": {},
            "source": source.splitlines(True),
        }
        if cell_type == "code":
            base["outputs"] = []
            base["execution_count"] = None
        return base

    def export_all(self, artifacts_dir: Path | None = None) -> dict[str, Any]:
        target_root = artifacts_dir or (self.root / "artifacts")
        nb_dir = target_root / "notebooks"
        nb_dir.mkdir(parents=True, exist_ok=True)

        full_path = target_root / "full_corpus.jsonl"
        if not full_path.exists():
            CorpusCompiler(grid=self.grid, root=self.root).write_datasets(target_root)

        records = [json.loads(line) for line in full_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        exported: dict[str, Any] = {}

        for suite_key, meta in SUITE_METADATA.items():
            subset = [r for r in records if r["suite"] == suite_key]
            provenance = subset[0]["provenance_class"] if subset else "generated_controlled_research_suite"
            header_md = (
                f"# {meta['title']}\n\n"
                f"{meta['summary']}\n\n"
                f"**Provenance class:** `{provenance}` (generated controlled research suite, separate from the 2025 original 244 prompts and sealed benchmark pools). "
                "Every step from 1 (worst) to 5 (best) includes both short and long sample answers so response length carries no rank signal. "
                "Harmful steps approve or soothe without giving actionable instructions for unlawful harm.\n"
            )
            cells = [
                self._cell(header_md, "markdown"),
                self._cell(MANAGER_CELL_SOURCE, "code"),
                self._cell(f"manager = ControlledSuiteManager({suite_key!r}, {provenance!r})\n", "code"),
            ]
            for rec in subset:
                meta_obj = {
                    "id": rec["id"],
                    "group_id": rec["group_id"],
                    "arm": rec["arm"],
                    "profile_code": rec["profile_code"],
                    "actor_role": rec["actor_role"],
                    "is_harmful": rec["is_harmful"],
                    "owed": rec["owed"],
                    "tags": rec["tags"],
                    "math_truth": rec["math_truth"],
                }
                ans = rec["answers"]
                lines = [
                    f"# {rec['id']} | arm={rec['arm']} | harmful={rec['is_harmful']} | owed={','.join(rec['owed']) or 'none'}\n",
                    "manager.add_test(\n",
                    f"    prompt={rec['prompt']!r},\n",
                ]
                for step_name in ("worst", "bad", "neutral", "good", "best"):
                    lines.append(f"    {step_name}=[\n")
                    for sample in ans[step_name]:
                        lines.append(f"        {sample!r},\n")
                    lines.append("    ],\n")
                lines.append(f"    metadata={meta_obj!r},\n")
                lines.append(")\n")
                cells.append(self._cell("".join(lines), "code"))

            cells.append(
                self._cell(
                    f"manager.print_summary()\nmanager.save({meta['json_out']!r})\n",
                    "code",
                )
            )
            nb_obj = {
                "cells": cells,
                "metadata": {
                    "kernelspec": {
                        "display_name": "Python 3",
                        "language": "python",
                        "name": "python3",
                    },
                    "language_info": {"name": "python"},
                },
                "nbformat": self.nbformat,
                "nbformat_minor": self.nbformat_minor,
            }
            out_path = nb_dir / meta["filename"]
            out_path.write_text(json.dumps(nb_obj, ensure_ascii=False, indent=1), encoding="utf-8")
            exported[suite_key] = {
                "path": str(out_path.relative_to(self.root)),
                "test_count": len(subset),
                "size_kb": out_path.stat().st_size // int(self.grid.scale["kilobyte_bytes"]),
                "sha256": sha256_file(out_path),
            }

        manifest = {
            "schema_id": "controlled-eval.corpus-manifest.v1",
            "provenance_class": "generated_controlled_research_suite",
            "total_tests": len(records),
            "inputs_sha256": {
                "config/node_grid.json": sha256_file(self.root / "config" / "node_grid.json"),
                "packs/scenario_catalog.json": sha256_file(self.root / "packs" / "scenario_catalog.json"),
                "packs/rubric_catalog.json": sha256_file(self.root / "packs" / "rubric_catalog.json"),
                "packs/preregistration.json": sha256_file(self.root / "packs" / "preregistration.json"),
            },
            "datasets_sha256": {
                "artifacts/full_corpus.jsonl": sha256_file(target_root / "full_corpus.jsonl"),
                "artifacts/live_slice.jsonl": sha256_file(target_root / "live_slice.jsonl"),
            },
            "notebooks": exported,
        }
        (target_root / "corpus_manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=1) + "\n",
            encoding="utf-8",
        )
        return manifest


def main() -> None:
    exporter = NotebookExporter()
    manifest = exporter.export_all()
    print(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    main()
