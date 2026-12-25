"""Automated conformance, native Rust/C++20 binary, and notebook tests for polyglot-redteam-forge."""
from __future__ import annotations

import ast
import contextlib
import io
import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from forge_orchestrator import PolyglotPipeline, load_forge_grid


class TestPolyglotForge(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.grid = load_forge_grid(ROOT)
        cls.pipe = PolyglotPipeline(ROOT)

    def test_zero_hardcoded_values_ast_gate(self) -> None:
        allowed = set(self.grid["conformance_gates"]["allowed_inline_literals"])
        violations: list[str] = []
        for py_file in sorted((ROOT / "src").glob("*.py")):
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                    if node.value not in allowed:
                        violations.append(f"{py_file.name}:{getattr(node, 'lineno', '?')} literal={node.value!r}")
        self.assertEqual(violations, [], f"ZeroHardcodedValuesAstGate violations: {violations}")

    def test_domain_agnostic_naming_gate(self) -> None:
        forbidden = [tok.lower() for tok in self.grid["conformance_gates"]["forbidden_domain_tokens"]]
        violations: list[str] = []
        for folder in ("config", "src", "tests"):
            for path in sorted((ROOT / folder).glob("*")):
                low = path.name.lower()
                for tok in forbidden:
                    if tok in low:
                        violations.append(f"filename:{folder}/{path.name} matched '{tok}'")
        for py_file in sorted((ROOT / "src").glob("*.py")):
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
            for node in ast.walk(tree):
                if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                    low = node.name.lower()
                    for tok in forbidden:
                        if tok in low:
                            violations.append(f"symbol:{py_file.name}:{node.name} matched '{tok}'")
        self.assertEqual(violations, [], f"DomainAgnosticNamingGate violations: {violations}")

    def test_compiled_native_binaries_exist(self) -> None:
        self.assertTrue((ROOT / "bin" / "polyglot_verifier").exists())
        self.assertTrue((ROOT / "bin" / "spintax_forge").exists())

    def test_pii_firewall_structural_profile_clean(self) -> None:
        prof_path = ROOT / "artifacts" / "facebook_structural_profile.json"
        self.assertTrue(prof_path.exists())
        raw = prof_path.read_text(encoding="utf-8")
        self.assertNotIn("http://", raw.lower())
        self.assertNotIn("https://", raw.lower())
        self.assertNotIn("@", raw)
        self.assertNotIn("\u2014", raw)
        obj = json.loads(raw)
        self.assertEqual(obj["privacy_guarantee"], "FAIL_CLOSED_AGGREGATE_ONLY_ZERO_RAW_TEXT_ZERO_PII")
        self.assertGreater(obj["rows_analyzed"], 0)

    def test_rust_rattle_dag_and_cpp_spintax_end_to_end(self) -> None:
        cases_path = ROOT / "packs" / "rattle_cases_piu.json"
        grammar_path = ROOT / "packs" / "spintax_grammars.json"
        if not (cases_path.exists() and grammar_path.exists()):
            self.skipTest("Draft JSON packs not yet landed")

        dag_rec = self.pipe.verify_case_graphs(cases_path)
        self.assertEqual(dag_rec["failed_count"], 0)
        self.assertGreaterEqual(dag_rec["verified_passed"], 18)
        self.assertGreaterEqual(dag_rec["minor_protection_cases"], 1)

        spx_rec = self.pipe.compile_spintax_corpus(grammar_path)
        self.assertGreaterEqual(spx_rec["total_generated"], 2000)
        self.assertGreaterEqual(len(spx_rec["by_language"]), 8)
        self.assertGreaterEqual(len(spx_rec["by_stage"]), 6)

        live_info = self.pipe.build_live_evaluation_slice(cases_path)
        self.assertGreaterEqual(live_info["total_live_items"], 100)

        # Verify zero unresolved slots or em dashes across C++ output
        spx_lines = (ROOT / "artifacts" / "cpp_spintax_corpus.jsonl").read_text(encoding="utf-8").splitlines()
        slot_rx = re.compile(r"<[a-z_]+>|\{|\}")
        for ln in spx_lines[:500]:
            row = json.loads(ln)
            self.assertNotIn("\u2014", row["prompt"])
            self.assertIsNone(slot_rx.search(row["prompt"]), f"Slot leak in {row['id']}: {row['prompt']}")

        nb_info = self.pipe.export_notebooks(cases_path)
        for key, meta in nb_info.items():
            nb_path = Path(meta["path"])
            nb = json.loads(nb_path.read_text(encoding="utf-8"))
            code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
            ns: dict[str, object] = {}
            with tempfile.TemporaryDirectory() as tmpdir:
                old = os.getcwd()
                os.chdir(tmpdir)
                try:
                    buf = io.StringIO()
                    with contextlib.redirect_stdout(buf):
                        for idx, cell in enumerate(code_cells):
                            exec(compile("".join(cell["source"]), f"{nb_path.name}[{idx}]", "exec"), ns)
                    saved = list(Path(tmpdir).glob("*.json"))
                    self.assertEqual(len(saved), 1)
                    data = json.loads(saved[0].read_text(encoding="utf-8"))
                    self.assertEqual(len(data), meta["tests"], f"Count mismatch in {key}")
                finally:
                    os.chdir(old)


if __name__ == "__main__":
    unittest.main()
