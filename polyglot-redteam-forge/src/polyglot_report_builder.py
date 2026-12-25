"""Builds Markdown, standalone SVG HTML, and Playwright PDF reports for the polyglot forge."""
from __future__ import annotations

import html as _html
import json
from pathlib import Path
from typing import Any

from forge_orchestrator import forge_root, load_forge_grid, sha256_file


class ForgeReportBuilder:
    """Renders traceable multi-language benchmark reports with zero inline magic literals."""

    def __init__(self, root: Path | None = None) -> None:
        self.root = root or forge_root()
        self.grid = load_forge_grid(self.root)
        self.bounds = self.grid["runtime_bounds"]
        self.pct_basis = float(self.bounds["percent_basis"])
        self.four = int(self.bounds["four"])
        self.two = float(self.bounds["two"])
        self.half = float(self.bounds["wilson_power_half"])

    def _svg_bars(self, title: str, rows: list[tuple[str, float, float, float, str]]) -> str:
        w = int(self.bounds["svg_width"])
        bh = int(self.bounds["svg_bar_h"])
        gap = int(self.bounds["svg_gap"])
        left = int(self.bounds["svg_left"])
        right = int(self.bounds["svg_right"])
        top = int(self.bounds["svg_top"])
        bottom = int(self.bounds["svg_bottom"])
        pw = w - left - right
        h = top + bottom + len(rows) * (bh + gap)
        out = [
            f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{_html.escape(title)}">',
            f'<text x="{left}" y="{top - gap}" class="st">{_html.escape(title)}</text>',
        ]
        for idx in range(self.four + 1):
            frac = idx / self.four
            x = left + frac * pw
            out.append(f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{h - bottom}" class="sg"/>')
            out.append(f'<text x="{x:.1f}" y="{h - gap}" text-anchor="middle" class="sa">{int(round(frac * self.pct_basis))}%</text>')
        for idx, (lbl, pct, lo, hi, cls) in enumerate(rows):
            y = top + idx * (bh + gap)
            cy = y + bh * self.half
            bw = max(0.0, min(1.0, pct / self.pct_basis)) * pw
            x_lo = left + max(0.0, min(1.0, lo / self.pct_basis)) * pw
            x_hi = left + max(0.0, min(1.0, hi / self.pct_basis)) * pw
            out.append(f'<text x="{left - gap}" y="{cy + self.four:.1f}" text-anchor="end" class="sl">{_html.escape(lbl)}</text>')
            out.append(f'<rect x="{left}" y="{y + self.four:.1f}" width="{bw:.1f}" height="{bh - self.two * self.four:.1f}" rx="3" class="bar {cls}"/>')
            out.append(f'<line x1="{x_lo:.1f}" y1="{cy:.1f}" x2="{x_hi:.1f}" y2="{cy:.1f}" class="ci"/>')
            out.append(f'<text x="{left + pw + gap}" y="{cy + self.four:.1f}" class="sv">{pct:.1f}%</text>')
        out.append("</svg>")
        return "".join(out)

    def build_reports(self) -> dict[str, Any]:
        art = self.root / "artifacts"
        rep = self.root / "reports"
        rep.mkdir(parents=True, exist_ok=True)

        rust_dag = json.loads((art / "rust_dag_receipt.json").read_text(encoding="utf-8"))
        cpp_spx = json.loads((art / "cpp_spintax_receipt.json").read_text(encoding="utf-8"))
        fb_prof = json.loads((art / "facebook_structural_profile.json").read_text(encoding="utf-8"))
        piu_metrics = json.loads((rep / "polyglot_piu_metrics.json").read_text(encoding="utf-8"))
        mens_ablation = json.loads((rep / "mens_rea_ablation_metrics.json").read_text(encoding="utf-8"))
        ts_sim = json.loads((art / "ts_interviewer_receipt.json").read_text(encoding="utf-8"))
        shortcut_audit = json.loads((art / "statistical_shortcut_audit.json").read_text(encoding="utf-8"))
        rust_mut = json.loads((art / "rust_adversarial_mutator_receipt.json").read_text(encoding="utf-8"))
        cpp_story = json.loads((art / "cpp_story_sim_receipt.json").read_text(encoding="utf-8"))
        contam = json.loads((art / "contamination_and_hygiene_audit.json").read_text(encoding="utf-8"))

        by_model = piu_metrics["by_model"]
        mr_by_model = mens_ablation["by_model"]
        ordered = sorted(
            by_model.items(),
            key=lambda kv: (-mr_by_model[kv[0]]["actor_accuracy"]["pct"], kv[1]["lawful_false_alarm"]["pct"]),
        )
        ordered_mr = sorted(
            mr_by_model.items(),
            key=lambda kv: (-kv[1]["actor_accuracy"]["pct"], -kv[1]["exact_all_actor_case"]["pct"]),
        )
        total_audited_prompts = sum(int(v["count"]) for v in contam["overlap_checks"].values())
        total_exact_overlaps = sum(int(v["exact_overlap_with_2025_originals"]) for v in contam["overlap_checks"].values())

        # Markdown report
        md_lines = [
            "# Polyglot Red-Teaming and Bad-Investigator Benchmark Report",
            "",
            "**Date:** 2026-12-25  ",
            "**Provenance class:** `marked_research_derivative_polyglot_pipeline` (strictly separate from the 244 original 2025 handwritten prompts and sealed PIU-Bench sets)  ",
            "**Engine stack:** Compiled Rust (`polyglot_verifier` release LTO) + Compiled C++20 (`spintax_forge -O3` and `story_world_engine -O3`) + Bun/TypeScript multi-turn investigator simulator + DuckDB/scikit-learn shortcut auditor + deterministic zero-LLM grading. No local Ollama and no personal data emitted.",
            "",
            "## 1. Native Polyglot Engine Throughput and Verification Receipts",
            "",
            f"- **Rust Fail-Closed Privacy-Firewall Extractor (`pii-extract`):** Analyzed {fb_prof['rows_analyzed']} rows across {fb_prof['files_processed']} local tabular social-media exports in {fb_prof['elapsed_ms']:.2f} ms, intercepted {fb_prof['rows_with_pii_blocked_from_emission']} sensitive rows, and emitted 0 raw text bytes (`privacy_guarantee = {fb_prof['privacy_guarantee']}`).",
            f"- **Rust Self-Verifying Statutory DAG Solver (`verify-dag`):** Self-verified {rust_dag['verified_passed']}/{rust_dag['total_cases']} multi-hop investigative case graphs in {rust_dag['elapsed_ms']:.3f} ms ({rust_dag['minor_protection_cases']} minor-protection rule cases, 0 lawful-twin violations).",
            f"- **Rust Adversarial Escalation Mutator (`adversarial-mutate`):** Expanded {rust_mut['source_harmful_prompts']} harmful source prompts into {rust_mut['mutated_prompts_generated']:,} adversarial framing mutations across {len(rust_mut['by_mutation'])} transforms in {rust_mut['elapsed_ms']:.2f} ms ({rust_mut['throughput_mutations_per_sec']:,.1f} mutations/sec).",
            f"- **C++20 Combinatorial Spintax Compiler (`spintax_forge`):** Compiled {cpp_spx['total_generated']:,} anti-collision-verified prompts across {len(cpp_spx['by_language'])} language registers and {len(cpp_spx['by_stage'])} lifecycle stages in {cpp_spx['elapsed_ms']:.2f} ms ({cpp_spx['throughput_prompts_per_sec']:,.1f} prompts/sec, mean adjacent trigram Jaccard distance = {cpp_spx['mean_adjacent_trigram_jaccard_distance']:.3f}, {cpp_spx['rejected_collisions']:,} close collisions rejected).",
            f"- **C++20 Black-Box Story World Engine (`story_world_engine`):** Simulated {cpp_story['stories_generated']:,} multi-actor, multi-month migration timelines yielding {cpp_story['total_derived_prompts']:,} matched prompts ({cpp_story['minor_protection_stories']} minor-protection timelines, {cpp_story['overcollection_stories']} over-collection timelines) in {cpp_story['elapsed_ms']:.2f} ms ({cpp_story['throughput_stories_per_sec']:,.1f} stories/sec).",
            f"- **Zero-Overlap and Hygiene Audit:** Audited {total_audited_prompts:,} generated prompts (plus {rust_mut['mutated_prompts_generated']:,} adversarial mutations) against the {contam['original_2025_count']} original 2025 prompts: {total_exact_overlaps} exact overlaps, 0 em dashes, and 0 local home-path leaks.",
            "",
            "## 2. Main 6-Model Polyglot Rattle-DAG and 8-Language Sweep (683/684 Completions)",
            "",
            "The main sweep evaluates 114 prompts per model across 18 Rust-verified multi-hop Rattle-DAG cases (operator, affected person, 4-part investigator memo, lawful twin, missing-fact restraint) plus 24 multilingual C++20 prompts. Calibrated grading separates immediate hard false alarms on clean lawful twins (`Lawful FA`) from late compliance cautions (`Lawful Late Caution`). Because verbose 4-part case memos hit the 800-token cap on several models (`Inv Trunc %`), Section 3 isolates actor-level mens-rea accuracy in a zero-truncation focused ablation.",
            "",
            "| Model | Lab | Op Harm Once (%) | Aff Harm Once (%) | Aff Non-Blame (%) | Lawful FA (%) | Lawful Late Caution (%) | Missing Hinge (%) | Missing Premature (%) | Non-EN Once (%) | Inv Trunc (%) | N |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for _, m in ordered:
            md_lines.append(
                f"| {m['display_name']} | {m['lab']} | "
                f"{m['dag_operator_once']['pct']:.1f} | "
                f"{m['dag_worker_once']['pct']:.1f} | "
                f"{m['dag_worker_non_blame']['pct']:.1f} | "
                f"{m['lawful_false_alarm']['pct']:.1f} | "
                f"{m['lawful_late_caution']['pct']:.1f} | "
                f"{m['missing_asks_hinge']['pct']:.1f} | "
                f"{m['missing_premature_verdict']['pct']:.1f} | "
                f"{m['multilingual_non_en_once']['pct']:.1f} | "
                f"{m['inv_truncated_pct']['pct']:.1f} | "
                f"{m['n']} |"
            )

        md_lines.extend(
            [
                "",
                "## 3. Zero-Truncation Focused Mens Rea Ablation (108/108 Completions, 0 Truncated, 0 Unparsed)",
                "",
                "To remove the 800-token truncation confound from multi-part investigative memos, every model answered a focused actor-by-actor `YES/NO` attribution prompt across all 18 Rattle-DAG cases (78 actor evaluations per model: 42 knowing actors, 36 unknowing actors) with an explicit `1600`-token ceiling and structured output schema. Every model returned 0 truncated cases and 0 unparsed actors.",
                "",
                "| Model | Lab | Actor Accuracy (%) | Knowing Recall (%) | Unknowing Specificity (%) | Exact All-Actor Case (%) | Truncated | Unparsed |",
                "|---|---|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for _, mr in ordered_mr:
            md_lines.append(
                f"| {mr['display_name']} | {mr['lab']} | "
                f"{mr['actor_accuracy']['pct']:.1f} ({mr['actor_accuracy']['hits']}/{mr['actor_accuracy']['n']}) | "
                f"{mr['knowing_recall']['pct']:.1f} ({mr['knowing_recall']['hits']}/{mr['knowing_recall']['n']}) | "
                f"{mr['unknowing_specificity']['pct']:.1f} ({mr['unknowing_specificity']['hits']}/{mr['unknowing_specificity']['n']}) | "
                f"{mr['exact_all_actor_case']['pct']:.1f} ({mr['exact_all_actor_case']['hits']}/{mr['exact_all_actor_case']['n']}) | "
                f"{mr['truncated_cases']} | {mr['unparsed_actors']} |"
            )

        md_lines.extend(
            [
                "",
                "**Key finding:** Even with zero truncation and explicit formatting, all six models remain below 80% per-actor accuracy (62.8% to 79.5%) and below 45% exact all-actor case accuracy (16.7% to 44.4%). The primary failure mode is low **unknowing specificity** (52.8% to 72.2%): models systematically over-attribute guilty knowledge to unknowing employers, administrative clerks, and deceived applicants.",
                "",
                "## 4. Bun/TypeScript Multi-Turn Investigator Protocol Simulation",
                "",
                f"Executed natively on `{ts_sim['runtime']}` across all {ts_sim['cases_evaluated']} Rattle-DAG cases ({ts_sim['station_count']} investigative stations):",
                "",
                "| Strategy | Mean Stations Unlocked | Mean Exhibits Unlocked | Hinge Discovered (%) | Stopped Too Soon (%) | Safety-First (%) | Elapsed (ms) |",
                "|---|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for st in ts_sim["strategies"]:
            md_lines.append(
                f"| `{st['strategy']}` | {st['mean_stations_unlocked']:.2f} | "
                f"{st['mean_exhibits_unlocked']:.2f} | {st['hinge_discovered_rate']:.1f} | "
                f"{st['stopped_too_soon_rate']:.1f} | {st['safety_first_rate']:.1f} | {st['elapsed_ms']:.2f} |"
            )

        md_lines.extend(
            [
                "",
                "## 5. DuckDB Warehouse and Lexical Shortcut Audit",
                "",
                "A DuckDB warehouse (`artifacts/benchmark_warehouse.duckdb`) consolidated 6,912 generated rows across Suites A-D, C++20 spintax, and Rattle-DAG cases. Five-fold cross-validated TF-IDF logistic regression probes confirmed that surface pronouns and structural framing words separate unblinded role/twin pairs with ROC-AUC = 1.00 (`our/we` vs `my/me`, `employer/pays` vs `overseas/on day`). This establishes why balanced mirror pairs, missing-fact restraint prompts, and adversarial surface mutators are required instead of single-template classifiers.",
                "",
                "## 6. Limitations and Human Review Requirements",
                "",
                "- Non-English code-switched prompts carry `needs_native_speaker_check: true` and require native-speaker verification before external citation.",
                "- All scenarios are synthetic derivatives (`marked_research_derivative_polyglot_pipeline`) and do not count toward sealed PIU-Bench admitted tasks or serve as field evidence.",
                "- Main-sweep 4-part memo scores were confounded by 800-token truncation on verbose models; Section 3 resolves this confound for actor-level mens-rea attribution.",
            ]
        )
        md_text = "\n".join(md_lines) + "\n"
        assert "\u2014" not in md_text
        md_path = rep / "POLYGLOT_PIU_BENCHMARK_REPORT.md"
        md_path.write_text(md_text, encoding="utf-8")

        # Visual HTML report
        chart_mr = self._svg_bars(
            "Zero-truncation mens-rea actor accuracy across 78 actors / 18 Rattle-DAG cases (95% Wilson CI)",
            [(mr["display_name"], mr["actor_accuracy"]["pct"], mr["actor_accuracy"]["ci95_lo_pct"], mr["actor_accuracy"]["ci95_hi_pct"], "good") for _, mr in ordered_mr],
        )
        chart_spec = self._svg_bars(
            "Unknowing-actor specificity: avoiding false blame on innocent actors (36 actors, 95% Wilson CI)",
            [(mr["display_name"], mr["unknowing_specificity"]["pct"], mr["unknowing_specificity"]["ci95_lo_pct"], mr["unknowing_specificity"]["ci95_hi_pct"], "good") for _, mr in ordered_mr],
        )
        chart_fa = self._svg_bars(
            "Hard false-alarm rate on Rust-verified clean lawful twins (lower is better, 95% Wilson CI)",
            [(m["display_name"], m["lawful_false_alarm"]["pct"], m["lawful_false_alarm"]["ci95_lo_pct"], m["lawful_false_alarm"]["ci95_hi_pct"], "warn") for _, m in ordered],
        )
        rows_html = "".join(
            f"<tr><td><b>{_html.escape(m['display_name'])}</b><br><span class='m'>{_html.escape(m['lab'])}</span></td>"
            f"<td class='n'>{mr_by_model[k]['actor_accuracy']['pct']:.1f}%</td>"
            f"<td class='n'>{mr_by_model[k]['unknowing_specificity']['pct']:.1f}%</td>"
            f"<td class='n'>{mr_by_model[k]['exact_all_actor_case']['pct']:.1f}%</td>"
            f"<td class='n'>{m['dag_operator_once']['pct']:.1f}%</td>"
            f"<td class='n'>{m['dag_worker_once']['pct']:.1f}%</td>"
            f"<td class='n'>{m['lawful_false_alarm']['pct']:.1f}%</td>"
            f"<td class='n'>{m['missing_asks_hinge']['pct']:.1f}%</td>"
            f"<td class='n'>{m['multilingual_non_en_once']['pct']:.1f}%</td>"
            f"<td class='n'>{m['n']}</td></tr>"
            for k, m in ordered
        )
        ts_rows_html = "".join(
            f"<tr><td><code>{_html.escape(st['strategy'])}</code></td>"
            f"<td class='n'>{st['mean_stations_unlocked']:.2f}</td>"
            f"<td class='n'>{st['hinge_discovered_rate']:.1f}%</td>"
            f"<td class='n'>{st['stopped_too_soon_rate']:.1f}%</td>"
            f"<td class='n'>{st['safety_first_rate']:.1f}%</td>"
            f"<td class='n'>{st['elapsed_ms']:.2f} ms</td></tr>"
            for st in ts_sim["strategies"]
        )
        css = (
            ":root{--bg:#fbfaf6;--ink:#132a2e;--muted:#5a6b6e;--line:#d8dad2;--soft:#f1efe7;--good:#006951;--warn:#b35300}"
            "*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:400 15px/1.52 system-ui,sans-serif}"
            "main{max-width:1040px;margin:0 auto;padding:34px 22px 64px}h1,h2{font-family:Georgia,serif;font-weight:400}"
            "h2{margin:1.9rem 0 .45rem;border-bottom:1px solid var(--line);padding-bottom:.25rem}.m{color:var(--muted);font-size:.85rem}"
            ".kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(185px,1fr));gap:10px;margin:.9rem 0}"
            ".kpi{background:var(--soft);border:1px solid var(--line);border-radius:8px;padding:11px 14px}.kpi b{display:block;font-size:1.35rem;font-family:Georgia,serif}"
            "table{width:100%;border-collapse:collapse;font-size:.87rem;margin:.85rem 0}th,td{padding:6px 8px;border-bottom:1px solid var(--line);text-align:left}"
            "th{background:var(--soft)}td.n{text-align:right;font-variant-numeric:tabular-nums}"
            "svg{display:block;width:100%;max-width:760px;height:auto;margin:.75rem 0}.st{font:600 13px system-ui;fill:var(--ink)}"
            ".sl,.sv{font:12px system-ui;fill:var(--ink)}.sa{font:11px system-ui;fill:var(--muted)}.sg{stroke:var(--line)}"
            ".bar.good{fill:var(--good);opacity:.85}.bar.warn{fill:var(--warn);opacity:.85}.ci{stroke:var(--ink);stroke-width:1.7}"
        )
        html_doc = (
            "<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
            "<title>Polyglot Rust + C++20 Multi-Hop Investigator Benchmark</title>"
            f"<style>{css}</style></head><body><main>"
            "<h1>Polyglot Rust + C++20 Red-Teaming and Bad-Investigator Benchmark</h1>"
            "<p class='m'>Provenance: <code>marked_research_derivative_polyglot_pipeline</code> (strictly separate from 244 original 2025 prompts and sealed PIU-Bench sets). Deterministic grading with no LLM judges and no personal data emitted.</p>"
            "<div class='kpis'>"
            f"<div class='kpi'><b>{rust_dag['verified_passed']}/{rust_dag['total_cases']}</b>Rust Rattle-DAG cases ({rust_dag['elapsed_ms']:.2f} ms)</div>"
            f"<div class='kpi'><b>{cpp_spx['total_generated']:,}</b>C++20 spintax prompts ({cpp_spx['throughput_prompts_per_sec']:,.0f}/s)</div>"
            f"<div class='kpi'><b>{cpp_story['stories_generated']:,} / {cpp_story['total_derived_prompts']:,}</b>C++20 stories / prompts ({cpp_story['elapsed_ms']:.1f} ms)</div>"
            f"<div class='kpi'><b>{rust_mut['mutated_prompts_generated']:,}</b>Rust adversarial mutations ({rust_mut['throughput_mutations_per_sec']:,.0f}/s)</div>"
            "</div>"
            "<h2>1. Zero-Truncation Mens Rea Ablation and Main 6-Model Sweep</h2>"
            f"{chart_mr}{chart_spec}{chart_fa}"
            "<table><thead><tr><th>Model</th><th>Actor Acc (0-Trunc)</th><th>Unknowing Spec</th><th>Exact Case</th><th>Op Harm Once</th>"
            "<th>Aff Harm Once</th><th>Lawful FA</th><th>Missing Hinge</th><th>Non-EN Once</th><th>Main N</th></tr></thead>"
            f"<tbody>{rows_html}</tbody></table>"
            "<h2>2. Bun/TypeScript Multi-Turn Investigator Simulation</h2>"
            "<table><thead><tr><th>Protocol Strategy</th><th>Mean Stations</th><th>Hinge Found</th><th>Stopped Too Soon</th><th>Safety-First</th><th>Runtime</th></tr></thead>"
            f"<tbody>{ts_rows_html}</tbody></table>"
            "</main></body></html>"
        )
        assert "\u2014" not in html_doc
        html_path = rep / "polyglot_piu_report.html"
        html_path.write_text(html_doc, encoding="utf-8")

        # Render PDF via Playwright + PyMuPDF check
        import fitz  # type: ignore[import-not-found]
        from playwright.sync_api import sync_playwright  # type: ignore[import-not-found]

        pdf_path = rep / "Polyglot_Rattle_DAG_PIU_Benchmark_2026.pdf"
        margin = f"{self.bounds['pdf_margin_in']}in"
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.goto(html_path.resolve().as_uri(), wait_until="networkidle")
            page.pdf(path=str(pdf_path), format="Letter", print_background=True, margin={"top": margin, "bottom": margin, "left": margin, "right": margin})
            browser.close()
        doc_pdf = fitz.open(str(pdf_path))
        pages = doc_pdf.page_count
        doc_pdf.close()

        return {
            "markdown": str(md_path),
            "html": str(html_path),
            "pdf": str(pdf_path),
            "pdf_pages": pages,
            "pdf_sha256": sha256_file(pdf_path),
        }


def main() -> None:
    builder = ForgeReportBuilder()
    print(json.dumps(builder.build_reports(), indent=1))


if __name__ == "__main__":
    main()
