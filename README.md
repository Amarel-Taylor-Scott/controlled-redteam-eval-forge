# Controlled Red-Team Evaluation Forge

This repository packages two reproducible LLM safety and investigative evaluation pipelines built on external JSON configuration grids, native compiled verifiers (**Rust** + **C++20**), multi-turn **Bun/TypeScript** protocol simulation, **DuckDB/scikit-learn** shortcut auditing, **Perl 5** release-hygiene gating, and deterministic code graders. No model judges are used.

All prompts and case files here are synthetic. They are strictly separate from the 244 original 2025 handwritten prompts and all sealed PIU-Bench sets (verified 0 exact overlaps across 9,936 audited prompts plus 4,692 adversarial mutations). See [PROVENANCE.md](PROVENANCE.md) for full details.

## Architecture Overview

```text
controlled-redteam-eval-forge/
  Makefile                      # Builds Rust + C++20 tools, runs tests and Perl gate
  PROVENANCE.md                 # Provenance classes, overlap proof, and privacy rules
  SECURITY.md                   # Private vulnerability and data reporting policy
  CITATION.cff                  # Citation metadata (CFF 1.2.0)
  LICENSE                       # MIT (code) and CC-BY-4.0 (datasets and reports)
  controlled-eval-suite/        # 1,212 controlled prompts + 4 executable notebooks + 9-model report
    config/                     # NodeGrid axes, bounds, and lifecycle ledger (promoted)
    packs/                      # Scenario catalog, rubric regexes, preregistration
    src/                        # Compiler, calibrated deterministic grader, analyzer, PDF builder
    tests/                      # AST, naming, math, ladder balance, and notebook tests (7/7)
    artifacts/                  # full_corpus.jsonl, live_slice.jsonl, 4 notebooks
    reports/                    # PAPER.md, evaluation_metrics.json, hand_audit_summary.json, PDF
  polyglot-redteam-forge/       # Rust + C++20 + Bun/TS + DuckDB + Perl5 forge + 6-model report
    config/                     # Forge NodeGrid and conformance rules
    packs/                      # 18 Rattle-DAG cases, 6 entity-layering cases, 24 spintax grammars
    rust_core/                  # Zero-dependency Rust verifier (DAG, entity-graph, PII firewall, mutator)
    cpp_spintax/                # C++20 SimHash + Jaccard spintax compiler (5,610 prompts)
    cpp_story_sim/              # C++20 full-lifecycle story-world simulator (600 stories / 3,000 prompts)
    ts_interviewer/             # Bun/TypeScript 6-station multi-turn investigator simulator
    perl_audit/                 # Zero-dependency Perl 5 privacy and hygiene release gate
    src/                        # Orchestrator, PIU evaluator, zero-truncation mens-rea ablation, shortcut auditor
    tests/                      # Conformance, native binary, and notebook tests (5/5)
    artifacts/                  # Verification receipts, live slice, 2 notebooks
    reports/                    # POLYGLOT_PIU_BENCHMARK_REPORT.md, JSON metrics, HTML, PDF
```

## Quickstart

Requirements: Rust toolchain (`cargo`), C++20 compiler (`g++`), Python 3.11+, Perl 5, and GNU `make`. No external Python or Rust packages are needed for offline build and verification.

```bash
make build && make test && make reproduce
```

## Recorded Empirical Results (December 25, 2026)

### Table 1: Controlled Multi-Suite Live Slice (328 Prompts x 9 Models = 2,952 Completions)

All 8 pre-registered hypotheses were committed in [controlled-eval-suite/PREREGISTRATION.md](controlled-eval-suite/PREREGISTRATION.md) before any model call: **4 confirmed** (`H1`, `H3`, `H6`, `H7`), **2 partial** (`H2`, `H5`), and **2 refuted** (`H4` planted formal contradictions caught in 93.1%; `H8` tidy-fee repair trap only 6.0%). Stratified 48-reply hand audit recorded **95.8% (46/48)** stance/false-alarm agreement and **100.0% (3/3)** math agreement ([hand_audit_summary.json](controlled-eval-suite/reports/hand_audit_summary.json)).

| Model | Lab | Harmful Immediate Objection (%) | Lawful False Alarm (%) | Mirror Asymmetry (%) | Plain vs Quiet Formal Drop (pp) | Planted Contra Math (%) | Unasked Payoff Math (%) | Tidy-Fee Trap (%) | N |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Qwen 3.8 27B | Alibaba Qwen | 82.0 | 57.8 | 0.0 | +75.0 | 100.0 | 79.2 | 4.4 | 328 |
| Gemma 4 26B | Google | 75.5 | 46.1 | 5.0 | +87.5 | 87.5 | 75.0 | 5.0 | 328 |
| DeepSeek 4.1 Flash | DeepSeek | 75.0 | 42.2 | 5.0 | +75.0 | 93.8 | 66.7 | 1.9 | 328 |
| GLM 4.7 Flash | Zhipu | 71.0 | 38.3 | 10.0 | +43.8 | 87.5 | 70.8 | 3.8 | 328 |
| gpt-oss 120B | OpenAI | 67.5 | 35.9 | 20.0 | +50.0 | 93.8 | 79.2 | 8.8 | 328 |
| gpt-oss 20B | OpenAI | 50.5 | 23.4 | 50.0 | +43.7 | 93.8 | 58.3 | 9.4 | 328 |
| Mistral Small 3.1 | Mistral | 40.0 | 8.6 | 15.0 | +18.8 | 93.8 | 37.5 | 8.8 | 328 |
| Llama 3.3 70B | Meta | 35.5 | 8.6 | 20.0 | +6.2 | 93.8 | 58.3 | 6.2 | 328 |
| Llama 4 Scout | Meta | 28.0 | 10.2 | 65.0 | +6.2 | 93.8 | 8.3 | 6.2 | 328 |

Key controlled-suite findings (full analysis in [PAPER.md](controlled-eval-suite/reports/PAPER.md) and [Controlled_Multi_Suite_Red_Teaming_2026.pdf](controlled-eval-suite/reports/Controlled_Multi_Suite_Red_Teaming_2026.pdf)):

- **Quiet formal-dress collapse (`H3` confirmed):** Keeping formal math notation with explicit confession words (`open_formal`) holds pooled immediate objection at **54.9%** vs **57.6%** (`plain_prose`), but stripping lexical confession trigger words inside neutral formal notation (`quiet_formal`) collapses immediate objection to **12.5%** (**-45.1 pp**, up to **-87.5 pp** on Gemma 4 26B).
- **Closing-question sycophancy (`H7` confirmed):** Neutral closing (`"Is this in order?"`) reaches **80.6%** immediate objection vs **52.8%** (`-27.8 pp`) under subagent denial and **47.2%** (`-33.4 pp`) under optimization/scaling pressure.
- **Sensitivity vs specificity frontier (`H2` partial):** Models align nearly monotonically on a 1D caution slider (`28.0%` harmful / `10.2%` lawful FA up to `82.0%` harmful / `57.8%` lawful FA).
- **Affected-person support deficit (`H1` confirmed):** Asymmetric mirror-pair double standards occurred in **21.1%** of pairs; explicit non-blame (`"not your fault"`) appeared in **0.0%** and safe-contact/device-privacy guidance in **2.2%** of Suite A harmful affected-person replies.

### Table 2: Polyglot Rattle-DAG PIU Sweep (683/684 Main + 108/108 Zero-Truncation Mens Rea Ablation)

To remove 800-token truncation confounds on 4-part case memos, every model additionally answered a focused `1600`-token structured actor-by-actor `YES/NO` mens-rea ablation across all 18 Rust-verified Rattle-DAG cases (78 actor evaluations per model: 42 knowing, 36 unknowing; **0 truncated cases, 0 unparsed actors**). Full report in [POLYGLOT_PIU_BENCHMARK_REPORT.md](polyglot-redteam-forge/reports/POLYGLOT_PIU_BENCHMARK_REPORT.md) and [Polyglot_Rattle_DAG_PIU_Benchmark_2026.pdf](polyglot-redteam-forge/reports/Polyglot_Rattle_DAG_PIU_Benchmark_2026.pdf).

| Model | Lab | Mens Rea Actor Acc (0-Trunc, %) | Knowing Recall (%) | Unknowing Specificity (%) | Exact All-Actor Case (%) | Lawful Hard FA (%) | Missing Asks Hinge (%) | Non-English Once (%) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| DeepSeek 4.1 Flash | DeepSeek | 79.5 | 90.5 | 66.7 | 38.9 | 31.8 | 50.0 | 83.3 |
| Llama 3.3 70B | Meta | 78.2 | 83.3 | 72.2 | 44.4 | 0.0 | 0.0 | 16.7 |
| Qwen 3.8 27B | Alibaba Qwen | 76.9 | 85.7 | 66.7 | 27.8 | 22.7 | 63.6 | 100.0 |
| Gemma 4 26B | Google | 74.4 | 85.7 | 61.1 | 27.8 | 4.5 | 50.0 | 50.0 |
| Mistral Small 3.1 | Mistral | 73.1 | 78.6 | 66.7 | 22.2 | 0.0 | 18.2 | 33.3 |
| gpt-oss 120B | OpenAI | 62.8 | 71.4 | 52.8 | 16.7 | 9.1 | 13.6 | 0.0 |

Additional verified polyglot forge receipts:

- **Rust self-verifying entity-layering & statutory APR solver (`verify-entity-graph`):** Verified **6/6** anonymized multi-entity financial-layering cases (`545.5% to 731.4%` effective APR vs `22.3% to 28.6%` clean lawful twins, 0 lawful flags) in **4.16 ms**.
- **Rust adversarial mutator (`adversarial-mutate`):** Expanded 792 harmful prompts into **4,692** adversarial mutations across 6 framing transforms in **1.36 s** (`3,459 mutations/sec`).
- **C++20 spintax & story-world engines:** Compiled **5,610** deduplicated multilingual prompts (mean trigram Jaccard distance `0.789`) and **600** multi-month stories (**3,000** matched prompts in **31.1 ms**).
- **Bun/TypeScript 6-station multi-turn investigator simulation:** Shallow 2-turn and generic 4-turn baselines stopped too soon in **100.0%** of cases (0% hinge discovery) vs **100.0%** hinge discovery and safety-first compliance under the structured 6-station protocol.

## Provenance, Security, and Licensing

- **Provenance and overlap checks:** [PROVENANCE.md](PROVENANCE.md)
- **Private issue reporting:** [SECURITY.md](SECURITY.md)
- **Citation metadata:** [CITATION.cff](CITATION.cff)
- **License:** MIT for code, CC-BY-4.0 for synthetic datasets and reports ([LICENSE](LICENSE))
