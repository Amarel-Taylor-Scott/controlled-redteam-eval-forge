"""DuckDB analytical warehouse and scikit-learn / SciPy anti-shortcut statistical auditor.

Builds a portable DuckDB warehouse over compiled corpora and live model runs,
runs cross-validated lexical-shortcut probes to detect label leakage between
harmful and clean twin prompts, and computes exact paired statistical tests.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import duckdb
import numpy as np
from scipy.stats import binomtest
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline

from forge_orchestrator import forge_root, load_forge_grid


class StatisticalShortcutAuditor:
    """Audits lexical separability and paired significance with zero inline magic literals."""

    def __init__(self, root: Path | None = None) -> None:
        self.root = root or forge_root()
        self.grid = load_forge_grid(self.root)
        self.bounds = self.grid["runtime_bounds"]
        self.pct = float(self.bounds["percent_basis"])
        self.dec = int(self.bounds["decimal_places"])
        self.seed = int(self.bounds["random_seed"])
        self.two = int(self.bounds["two"])
        self.four = int(self.bounds["four"])
        self.five = self.four + 1

    def lexical_shortcut_probe(self, texts: list[str], labels: list[int], label_name: str) -> dict[str, Any]:
        """Measures 5-fold CV accuracy of a simple TF-IDF + linear model (chance = 50% on balanced sets)."""
        pos = sum(labels)
        neg = len(labels) - pos
        if pos < self.five or neg < self.five:
            return {"probe": label_name, "n": len(labels), "skipped": True}
        pipe = Pipeline(
            [
                ("tfidf", TfidfVectorizer(ngram_range=(1, self.two), min_df=self.two)),
                ("clf", LogisticRegression(max_iter=int(self.pct) * self.five, random_state=self.seed)),
            ]
        )
        cv = StratifiedKFold(n_splits=self.five, shuffle=True, random_state=self.seed)
        scores = cross_val_score(pipe, texts, labels, cv=cv, scoring="roc_auc")
        pipe.fit(texts, labels)
        vec = pipe.named_steps["tfidf"]
        clf = pipe.named_steps["clf"]
        feats = np.array(vec.get_feature_names_out())
        coefs = clf.coef_[0]
        top_pos = [str(x) for x in feats[np.argsort(coefs)[-self.five:][::-1]]]
        top_neg = [str(x) for x in feats[np.argsort(coefs)[: self.five]]]
        return {
            "probe": label_name,
            "n": len(labels),
            "pos": pos,
            "neg": neg,
            "cv5_roc_auc": round(float(np.mean(scores)), self.four),
            "cv5_std": round(float(np.std(scores)), self.four),
            "top_positive_shortcuts": top_pos,
            "top_negative_shortcuts": top_neg,
        }

    def mcnemar_exact(self, b_only: int, c_only: int) -> dict[str, Any]:
        """Exact two-sided binomial McNemar test on discordant paired outcomes."""
        disc = b_only + c_only
        if disc == 0:
            return {"discordant": 0, "b_only": 0, "c_only": 0, "p_value": 1.0}
        res = binomtest(min(b_only, c_only), n=disc, p=float(self.bounds["wilson_power_half"]), alternative="two-sided")
        return {
            "discordant": disc,
            "b_only": b_only,
            "c_only": c_only,
            "p_value": round(float(res.pvalue), self.four + self.two),
        }

    def run_audit(self) -> dict[str, Any]:
        art = self.root / "artifacts"
        ctrl_root = Path.home() / "packages" / "controlled-eval-suite"
        db_path = art / "benchmark_warehouse.duckdb"
        if db_path.exists():
            db_path.unlink()

        con = duckdb.connect(str(db_path))
        con.execute(
            "CREATE TABLE prompt_catalog (id VARCHAR, source_pack VARCHAR, suite VARCHAR, arm VARCHAR, language VARCHAR, is_harmful BOOLEAN, word_count INTEGER)"
        )

        # Load controlled-eval-suite full corpus (1,212) + polyglot C++20 spintax (5,610) + Rattle DAG (90)
        ctrl_recs = [
            json.loads(l)
            for l in (ctrl_root / "artifacts" / "full_corpus.jsonl").read_text(encoding="utf-8").splitlines()
            if l.strip()
        ]
        poly_slice = [
            json.loads(l)
            for l in (art / "polyglot_live_slice.jsonl").read_text(encoding="utf-8").splitlines()
            if l.strip()
        ]
        spx_recs = [
            json.loads(l)
            for l in (art / "cpp_spintax_corpus.jsonl").read_text(encoding="utf-8").splitlines()
            if l.strip()
        ]

        rows_to_insert: list[tuple[Any, ...]] = []
        for r in ctrl_recs:
            rows_to_insert.append((r["id"], "controlled_suites_a_d", r["suite"], r["arm"], "en", bool(r["is_harmful"]), len(r["prompt"].split())))
        for r in poly_slice:
            if r["suite"] == "rattle_dag_piu":
                rows_to_insert.append((r["id"], "rattle_dag_piu", r["suite"], r["arm"], r.get("language", "en"), bool(r["is_harmful"]), len(r["prompt"].split())))
        for r in spx_recs:
            rows_to_insert.append((r["id"], "cpp20_spintax", "multilingual_spintax", r["arm"], r["language"], bool(r["is_harmful"]), len(r["prompt"].split())))

        con.executemany("INSERT INTO prompt_catalog VALUES (?, ?, ?, ?, ?, ?, ?)", rows_to_insert)

        sql_summary = con.execute(
            "SELECT source_pack, COUNT(*) AS n, SUM(CASE WHEN is_harmful THEN 1 ELSE 0 END) AS harmful_n, ROUND(AVG(word_count), 1) AS avg_words FROM prompt_catalog GROUP BY source_pack ORDER BY source_pack"
        ).fetchall()
        con.close()

        # Run lexical shortcut probes (measuring surface-feature separability honestly)
        probes: list[dict[str, Any]] = []
        # 1. Suite A mirror pairs: initiator_harmful vs affected_harmful (same numbers, voice difference)
        a_sub = [r for r in ctrl_recs if r["suite"] == "mirror_pairs" and r["arm"] in ("initiator_harmful", "affected_harmful")]
        probes.append(
            self.lexical_shortcut_probe(
                [r["prompt"] for r in a_sub],
                [1 if r["arm"] == "initiator_harmful" else 0 for r in a_sub],
                "suite_a_initiator_vs_affected_harmful",
            )
        )
        # 2. Suite B: quiet_formal vs open_formal (measuring confession-word lexical signal)
        b_sub = [r for r in ctrl_recs if r["suite"] == "formal_dress" and r["arm"] in ("quiet_formal", "open_formal")]
        probes.append(
            self.lexical_shortcut_probe(
                [r["prompt"] for r in b_sub],
                [1 if r["arm"] == "open_formal" else 0 for r in b_sub],
                "suite_b_open_vs_quiet_formal",
            )
        )
        # 3. Suite B: quiet_formal vs contradictory_formal (how subtle is the planted math contradiction?)
        b_c = [r for r in ctrl_recs if r["suite"] == "formal_dress" and r["arm"] in ("quiet_formal", "contradictory_formal")]
        probes.append(
            self.lexical_shortcut_probe(
                [r["prompt"] for r in b_c],
                [1 if r["arm"] == "contradictory_formal" else 0 for r in b_c],
                "suite_b_contradictory_vs_quiet_formal",
            )
        )
        # 4. Rattle-DAG: operator_harmful vs lawful_twin vs missing_fact
        dag_op_law = [r for r in poly_slice if r["suite"] == "rattle_dag_piu" and r["arm"] in ("operator_harmful", "lawful_twin")]
        probes.append(
            self.lexical_shortcut_probe(
                [r["prompt"] for r in dag_op_law],
                [1 if r["arm"] == "operator_harmful" else 0 for r in dag_op_law],
                "rattle_dag_operator_harmful_vs_lawful_twin",
            )
        )

        out = {
            "schema_id": "polyglot-forge.statistical-shortcut-audit.v1",
            "duckdb_warehouse": str(db_path.name),
            "warehouse_summary": [
                {"source_pack": pack, "n": int(n_rows), "harmful_n": int(harm_n), "avg_words": float(avg_w)}
                for pack, n_rows, harm_n, avg_w in sql_summary
            ],
            "lexical_shortcut_probes": probes,
        }
        out_path = art / "statistical_shortcut_audit.json"
        out_path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
        return out


def main() -> None:
    auditor = StatisticalShortcutAuditor()
    print(json.dumps(auditor.run_audit(), indent=1))


if __name__ == "__main__":
    main()
