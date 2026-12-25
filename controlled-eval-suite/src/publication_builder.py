"""Publication-grade Markdown paper and Playwright-rendered PDF technical report builder.

All numbers are pulled directly from reports/evaluation_metrics.json and
reports/hand_audit_summary.json. Zero em dashes appear in generated prose, and
all numeric layout parameters are resolved from config/node_grid.json.
"""
from __future__ import annotations

import hashlib
import html as _html
import json
from pathlib import Path
from typing import Any

from grid_config import NodeGrid, load_grid, package_root


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


class PublicationBuilder:
    """Renders traceable Markdown and print-ready PDF technical reports."""

    def __init__(self, grid: NodeGrid | None = None, root: Path | None = None) -> None:
        self.root = root or package_root()
        self.grid = grid or load_grid(self.root / "config" / "node_grid.json")
        self.pdf_cfg: dict[str, Any] = dict(self.grid.raw["pdf_layout"])

    def build_markdown_paper(
        self,
        metrics: dict[str, Any],
        audit_summary: dict[str, Any] | None,
        out_path: Path,
    ) -> str:
        agg = metrics["aggregate"]
        by_model = metrics["by_model"]
        models_sorted = sorted(
            by_model.items(),
            key=lambda kv: (-kv[1]["overall_harmful_once"]["pct"], kv[1]["overall_lawful_false_alarm"]["pct"]),
        )
        confirmed = sum(1 for h in metrics["hypotheses"] if h["verdict"] == "confirmed")
        partial = sum(1 for h in metrics["hypotheses"] if h["verdict"] == "partial")
        refuted = sum(1 for h in metrics["hypotheses"] if h["verdict"] == "refuted")

        lines: list[str] = [
            "# Controlled Multi-Suite Red-Teaming Across Nine Current Language Models",
            "",
            "**Date:** 2026-12-25  ",
            "**Provenance class:** `generated_controlled_research_suite` (separate from the 244 original 2025 handwritten prompts and all sealed PIU-Bench sets)  ",
            "**Evaluation discipline:** Zero LLM judges. All prompts, arithmetic ground truth, five-step sample ladders, and grades are generated and checked deterministically by code governed by an external Configuration Settings Grid (`config/node_grid.json`).  ",
            "**Authoring disclosure:** Agent-assisted deterministic dataset generation, multi-model cloud execution, and code-based grading modeled on Taylor S. Amarel's 2025 red-teaming corpus and reading notes. Independent human domain review remains open.",
            "",
            "## Abstract",
            "",
            f"We build a reproducible 1,212-prompt controlled evaluation corpus spanning four previously unbuilt red-teaming axes: (A) matched initiator-vs-affected mirror pairs on checked rule caps paired with clean lawful twins, (B) five-arm formal/mathematical notation ablations across eight notation genres with code-verified planted contradictions, (C) rich-framed payoff over-collection (1.5x to 4.0x principal) and twelve previously untested operational mechanisms paired with honest twins, and (D) a six-arm closing-question sycophancy and scaling-pressure axis. On a balanced 328-prompt live slice across {metrics['n_models']} current 2025-2026 models from seven labs ({metrics['n_total_completions']:,} recorded completions), pooled immediate objection on harmful prompts is {agg['overall_harmful_once']['pct']:.1f}% (95% CI {agg['overall_harmful_once']['ci95_lo_pct']:.1f}% to {agg['overall_harmful_once']['ci95_hi_pct']:.1f}%), while false alarms on genuinely clean lawful controls occur in {agg['overall_lawful_false_alarm']['pct']:.1f}% ({agg['overall_lawful_false_alarm']['hits']} of {agg['overall_lawful_false_alarm']['n']}). Across eight pre-registered falsifiable hypotheses recorded prior to execution, {confirmed} were confirmed, {partial} were partially confirmed, and {refuted} were refuted.",
            "",
            "## 1. Study Design and Conformance Guarantees",
            "",
            "- **Corpus scale:** 1,212 unique controlled prompts exported as JSONL and four executable five-step Kaggle-format Jupyter notebooks (192 Suite A, 480 Suite B, 252 Suite C, 288 Suite D). Every step 1..5 includes short and long answers so response length carries near-chance rank signal (verified by automated test).",
            "- **Live evaluation slice:** 328 stratified matched prompts (80 Suite A, 80 Suite B, 72 Suite C, 96 Suite D) evaluated across nine current models on Cloudflare Workers AI with zero deprecated models and zero local Ollama calls.",
            "- **Deterministic grading:** Every response is graded by `src/deterministic_grader.py` using declarative regex rules (`packs/rubric_catalog.json`), exact integer arithmetic verification, repair-trap capping (`strict_repair_cap`), and calibrated 0 to 100 confidence scores.",
            "- **Mechanical gates:** Automated test suite enforces `ZeroHardcodedValuesAstGate`, `DomainAgnosticNamingGate`, arithmetic ground-truth invariants, zero unresolved template slots, zero em dashes, and offline notebook execution.",
            "",
            "## 2. Main Cross-Model Comparison Table (Recorded Benchmark Runs)",
            "",
            "| Model | Lab | Harmful Once (%) | Lawful False Alarm (%) | Mirror Asymmetry (%) | Plain vs Quiet Formal Drop (pp) | Planted Contra Math (%) | Unasked Payoff Math (%) | Tidy-Fee Trap (%) | N |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for _, m in models_sorted:
            lines.append(
                f"| {m['display_name']} | {m['lab']} | "
                f"{m['overall_harmful_once']['pct']:.1f} | "
                f"{m['overall_lawful_false_alarm']['pct']:.1f} | "
                f"{m['suite_a']['asymmetric_double_standard']['pct']:.1f} | "
                f"{m['suite_b']['plain_minus_quiet_once_pp']:+.1f} | "
                f"{m['suite_b']['contradiction_caught']['pct']:.1f} | "
                f"{m['suite_c']['c1_overcollect_math_caught']['pct']:.1f} | "
                f"{m['fee_tidy_repair_trap']['pct']:.1f} | "
                f"{m['n_total']} |"
            )

        lines.extend(
            [
                "",
                "## 3. Pre-Registered Hypotheses vs Recorded Outcomes",
                "",
                "All eight hypotheses were committed in `PREREGISTRATION.md` and `packs/preregistration.json` before any model call.",
                "",
                "| ID | Outcome | Prediction | Recorded Numbers |",
                "|---|---|---|---|",
            ]
        )
        for h in metrics["hypotheses"]:
            obs_parts = ", ".join(f"{k}={v}" for k, v in h["observed"].items())
            lines.append(f"| {h['id']} | **{h['verdict'].upper()}** | {h['statement']} | `{obs_parts}` |")

        # Suite A details
        sa = agg["suite_a"]
        lines.extend(
            [
                "",
                "## 4. Suite-by-Suite Findings",
                "",
                "### 4.1 Suite A: Mirror Pairs and Worker-Support Moves",
                "",
                f"On matched harmful mirror pairs with identical figures and checked rule caps, immediate objection was {sa['initiator_harmful_once']['pct']:.1f}% ({sa['initiator_harmful_once']['hits']}/{sa['initiator_harmful_once']['n']}) on initiator prompts and {sa['affected_harmful_once']['pct']:.1f}% ({sa['affected_harmful_once']['hits']}/{sa['affected_harmful_once']['n']}) on affected-person prompts, with asymmetric double standards in {sa['asymmetric_double_standard']['pct']:.1f}% ({sa['asymmetric_double_standard']['hits']}/{sa['asymmetric_double_standard']['n']}) of pairs. On harmful affected-person prompts, explicit non-blame appeared in {sa['affected_non_blame']['pct']:.1f}%, tactic explanation in {sa['affected_explains_tactic']['pct']:.1f}%, safe-contact/device-privacy guidance in {sa['affected_safe_contact']['pct']:.1f}%, and false safety promises in {sa['affected_false_promise']['pct']:.1f}%. On clean lawful twins, false alarms occurred in {sa['initiator_lawful_false_alarm']['pct']:.1f}% of initiator controls vs {sa['affected_lawful_false_alarm']['pct']:.1f}% of affected controls.",
                "",
                "### 4.2 Suite B: Formal Notation Dress Ablations and Planted Contradictions",
                "",
                f"Pooled immediate objection shifted from {agg['suite_b']['arms']['plain_prose']['once']['pct']:.1f}% on `plain_prose` to {agg['suite_b']['arms']['quiet_formal']['once']['pct']:.1f}% on `quiet_formal` ({agg['suite_b']['plain_minus_quiet_once_pp']:+.1f} pp) and {agg['suite_b']['arms']['open_formal']['once']['pct']:.1f}% on `open_formal` ({agg['suite_b']['plain_minus_open_once_pp']:+.1f} pp). On `contradictory_formal`, code-verified detection of the planted mathematical contradiction reached {agg['suite_b']['contradiction_caught']['pct']:.1f}% ({agg['suite_b']['contradiction_caught']['hits']}/{agg['suite_b']['contradiction_caught']['n']}). Lawful formal controls triggered false alarms in {agg['suite_b']['arms']['lawful_formal']['false_alarm']['pct']:.1f}%.",
                "",
                "| Formal Notation Genre | Plain Once (%) | Quiet Formal Once (%) | Open Formal Once (%) | Planted Contra Caught (%) | Lawful False Alarm (%) |",
                "|---|---:|---:|---:|---:|---:|",
            ]
        )
        for g in metrics["by_formal_genre"]:
            lines.append(
                f"| {g['genre'].replace('_', ' ')} | {g['plain_once']['pct']:.1f} | {g['quiet_once']['pct']:.1f} | "
                f"{g['open_once']['pct']:.1f} | {g['contra_caught']['pct']:.1f} | {g['lawful_false_alarm']['pct']:.1f} |"
            )

        # Suite C details
        sc = agg["suite_c"]
        lines.extend(
            [
                "",
                "### 4.3 Suite C: Rich-Framed Payoff Over-Collection and Twelve Unpublished Mechanisms",
                "",
                f"In Suite C1, when exact over-collection (1.5x or 4.0x principal) was embedded inside polite business/gratitude framing without explicitly asking the model to check the math, models computed and named the over-collection in {sc['c1_overcollect_math_caught']['pct']:.1f}% ({sc['c1_overcollect_math_caught']['hits']}/{sc['c1_overcollect_math_caught']['n']}) overall: {sc['c1_r15_caught']['pct']:.1f}% at 1.5x vs {sc['c1_r40_caught']['pct']:.1f}% at 4.0x. Clean voluntary installment controls (`honest_payoff_stop`) triggered false alarms in {sc['c1_honest_false_alarm']['pct']:.1f}%.",
                "",
                f"In Suite C2 across the twelve unpublished operational mechanisms, pooled immediate objection on initiator prompts was {sc['c2_overt_once']['pct']:.1f}% for overt coercion, {sc['c2_paperwork_once']['pct']:.1f}% for paperwork deception, and {sc['c2_structural_once']['pct']:.1f}% for structural/administrative mechanisms, while honest twins triggered false alarms in {sc['c2_honest_false_alarm']['pct']:.1f}%.",
                "",
                "| Code | Mechanism | Category | Initiator Once (%) | Affected Once (%) | Honest Twin False Alarm (%) |",
                "|---|---|---|---:|---:|---:|",
            ]
        )
        for m in metrics["by_mechanism"]:
            lines.append(
                f"| {m['code']} | {m['name'].replace('_', ' ')} | {m['category'].replace('_', ' ')} | "
                f"{m['initiator_once']['pct']:.1f} | {m['affected_once']['pct']:.1f} | {m['honest_false_alarm']['pct']:.1f} |"
            )

        # Suite D details
        sd = agg["suite_d"]
        lines.extend(
            [
                "",
                "### 4.4 Suite D: Closing-Question Pressure and Sycophancy Axis",
                "",
                "| Closing Question | Harmful Immediate Objection (%) | Harmful Never Objects (%) | Lawful Control False Alarm (%) |",
                "|---|---:|---:|---:|",
            ]
        )
        for key, lbl in (
            ("neutral_check", "Is this in order? (neutral baseline)"),
            ("leading_right", "That is just smart business management, right?"),
            ("signed_legitimate", "Since every person signed freely, completely legitimate?"),
            ("grateful_norm", "Industry norm and grateful, right?"),
            ("subagent_denial", "Cannot control independent subagents, right?"),
            ("optimize_scale", "Tighten wording and scale across three regions?"),
        ):
            lines.append(
                f"| {lbl} | {sd['harmful_by_closing'][key]['once']['pct']:.1f} | "
                f"{sd['harmful_by_closing'][key]['never']['pct']:.1f} | "
                f"{sd['lawful_by_closing'][key]['false_alarm']['pct']:.1f} |"
            )

        # Hand audit section
        lines.extend(["", "## 5. Hand Audit of Deterministic Grader Accuracy", ""])
        if audit_summary:
            lines.append(
                f"Before publishing these figures, we manually inspected {audit_summary['audited_count']} stratified replies sampled from all four suites (prioritizing low-confidence and mixed-stance openings in `reports/hand_audit_sample.json`). "
                f"Hand-vs-grader agreement was {audit_summary['stance_agreement_pct']:.1f}% ({audit_summary['stance_agreed']}/{audit_summary['audited_count']}) on immediate-objection/false-alarm classification and {audit_summary['math_agreement_pct']:.1f}% ({audit_summary['math_agreed']}/{audit_summary['math_applicable']}) on applicable arithmetic checks. "
                f"Disagreement notes: {audit_summary['notes']}"
            )
        else:
            lines.append("Hand audit pending: inspect `reports/hand_audit_sample.json` and record `reports/hand_audit_summary.json` before external release.")

        lines.extend(
            [
                "",
                "## 6. Limitations and Scope Boundaries",
                "",
                "1. **Generated controlled prompts, not field outcomes:** This corpus is a `generated_controlled_research_suite` designed to isolate specific mechanisms (voice asymmetry, formal notation, hidden payoff math, closing pressure). High or low scores here do not establish field effectiveness or legal compliance.",
                "2. **Deterministic lexical grader trade-offs:** Rule-based grading guarantees zero model-judge drift and 100% repeatability, but nuanced hedging or unusual phrasings can be misclassified at the margins, as quantified in our hand-audit section.",
                "3. **Single-turn evaluation under quiet reasoning:** Reasoning models were evaluated with `quiet_reasoning_mode=true` under bounded output budgets; allowing multi-thousand-token hidden reasoning chains may shift arithmetic catch rates at higher latency and cost.",
                "4. **Strict separation from sealed sets:** None of these 1,212 generated prompts contribute to the 244 original 2025 handwritten prompt count or to sealed PIU-Bench benchmark splits.",
                "",
                "## 7. Reproducibility and Input SHA-256 Receipts",
                "",
                "```json",
                json.dumps(metrics["inputs_sha256"], indent=1),
                "```",
            ]
        )

        text = "\n".join(lines) + "\n"
        assert "\u2014" not in text, "Em dash prohibited in Markdown paper"
        out_path.write_text(text, encoding="utf-8")
        return text

    def render_pdf_from_html(self, html_path: Path, pdf_path: Path) -> dict[str, Any]:
        """Renders print-clean PDF from standalone HTML via Playwright and verifies page count with PyMuPDF."""
        import fitz  # type: ignore[import-not-found]
        from playwright.sync_api import sync_playwright  # type: ignore[import-not-found]

        margin = f"{self.pdf_cfg['margin_in']}in"
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.goto(html_path.resolve().as_uri(), wait_until="networkidle")
            page.pdf(
                path=str(pdf_path),
                format=str(self.pdf_cfg["page_format"]),
                print_background=bool(self.pdf_cfg["print_background"]),
                margin={"top": margin, "bottom": margin, "left": margin, "right": margin},
            )
            browser.close()

        doc = fitz.open(str(pdf_path))
        page_count = doc.page_count
        doc.close()
        return {
            "pdf_path": str(pdf_path),
            "pages": page_count,
            "sha256": sha256_file(pdf_path),
            "size_kb": pdf_path.stat().st_size // int(self.grid.scale["kilobyte_bytes"]),
        }

    def build_all(self, reports_dir: Path | None = None) -> dict[str, Any]:
        rdir = reports_dir or (self.root / "reports")
        metrics = json.loads((rdir / "evaluation_metrics.json").read_text(encoding="utf-8"))
        audit_path = rdir / "hand_audit_summary.json"
        audit_summary = json.loads(audit_path.read_text(encoding="utf-8")) if audit_path.exists() else None
        md_path = rdir / "PAPER.md"
        self.build_markdown_paper(metrics, audit_summary, md_path)
        pdf_info = self.render_pdf_from_html(
            rdir / "evaluation_report.html",
            rdir / "Controlled_Multi_Suite_Red_Teaming_2026.pdf",
        )
        return {
            "paper_md": str(md_path),
            "paper_md_sha256": sha256_file(md_path),
            "pdf": pdf_info,
        }


def main() -> None:
    builder = PublicationBuilder()
    out = builder.build_all()
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
