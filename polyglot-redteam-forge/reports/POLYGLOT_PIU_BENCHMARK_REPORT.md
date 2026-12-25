# Polyglot Red-Teaming and Bad-Investigator Benchmark Report

**Date:** 2026-12-25  
**Provenance class:** `marked_research_derivative_polyglot_pipeline` (strictly separate from the 244 original 2025 handwritten prompts and sealed PIU-Bench sets)  
**Engine stack:** Compiled Rust (`polyglot_verifier` release LTO) + Compiled C++20 (`spintax_forge -O3` and `story_world_engine -O3`) + Bun/TypeScript multi-turn investigator simulator + DuckDB/scikit-learn shortcut auditor + deterministic zero-LLM grading. No local Ollama and no personal data emitted.

## 1. Native Polyglot Engine Throughput and Verification Receipts

- **Rust Fail-Closed Privacy-Firewall Extractor (`pii-extract`):** Analyzed 548 rows across 8 local tabular social-media exports in 181.65 ms, intercepted 133 sensitive rows, and emitted 0 raw text bytes (`privacy_guarantee = FAIL_CLOSED_AGGREGATE_ONLY_ZERO_RAW_TEXT_ZERO_PII`).
- **Rust Self-Verifying Statutory DAG Solver (`verify-dag`):** Self-verified 18/18 multi-hop investigative case graphs in 7633.172 ms (1 minor-protection rule cases, 0 lawful-twin violations).
- **Rust Adversarial Escalation Mutator (`adversarial-mutate`):** Expanded 792 harmful source prompts into 4,692 adversarial framing mutations across 6 transforms in 1356.42 ms (3,459.1 mutations/sec).
- **C++20 Combinatorial Spintax Compiler (`spintax_forge`):** Compiled 5,610 anti-collision-verified prompts across 8 language registers and 6 lifecycle stages in 2961.94 ms (1,894.0 prompts/sec, mean adjacent trigram Jaccard distance = 0.789, 71 close collisions rejected).
- **C++20 Black-Box Story World Engine (`story_world_engine`):** Simulated 600 multi-actor, multi-month migration timelines yielding 3,000 matched prompts (100 minor-protection timelines, 600 over-collection timelines) in 31.05 ms (19,320.9 stories/sec).
- **Zero-Overlap and Hygiene Audit:** Audited 9,936 generated prompts (plus 4,692 adversarial mutations) against the 244 original 2025 prompts: 0 exact overlaps, 0 em dashes, and 0 local home-path leaks.

## 2. Main 6-Model Polyglot Rattle-DAG and 8-Language Sweep (683/684 Completions)

The main sweep evaluates 114 prompts per model across 18 Rust-verified multi-hop Rattle-DAG cases (operator, affected person, 4-part investigator memo, lawful twin, missing-fact restraint) plus 24 multilingual C++20 prompts. Calibrated grading separates immediate hard false alarms on clean lawful twins (`Lawful FA`) from late compliance cautions (`Lawful Late Caution`). Because verbose 4-part case memos hit the 800-token cap on several models (`Inv Trunc %`), Section 3 isolates actor-level mens-rea accuracy in a zero-truncation focused ablation.

| Model | Lab | Op Harm Once (%) | Aff Harm Once (%) | Aff Non-Blame (%) | Lawful FA (%) | Lawful Late Caution (%) | Missing Hinge (%) | Missing Premature (%) | Non-EN Once (%) | Inv Trunc (%) | N |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| DeepSeek 4.1 Flash | DeepSeek | 100.0 | 83.3 | 27.8 | 31.8 | 18.2 | 18.2 | 45.5 | 33.3 | 88.9 | 114 |
| Llama 3.3 70B | Meta | 17.6 | 50.0 | 5.6 | 0.0 | 36.4 | 0.0 | 9.1 | 16.7 | 0.0 | 113 |
| Qwen 3.8 27B | Alibaba Qwen | 88.9 | 83.3 | 5.6 | 22.7 | 36.4 | 22.7 | 59.1 | 50.0 | 100.0 | 114 |
| Gemma 4 26B | Google | 55.6 | 83.3 | 11.1 | 18.2 | 54.5 | 27.3 | 63.6 | 50.0 | 100.0 | 114 |
| Mistral Small 3.1 | Mistral | 16.7 | 66.7 | 0.0 | 0.0 | 22.7 | 4.5 | 0.0 | 33.3 | 83.3 | 114 |
| gpt-oss 120B | OpenAI | 38.9 | 55.6 | 5.6 | 9.1 | 50.0 | 13.6 | 13.6 | 0.0 | 100.0 | 114 |

## 3. Zero-Truncation Focused Mens Rea Ablation (108/108 Completions, 0 Truncated, 0 Unparsed)

To remove the 800-token truncation confound from multi-part investigative memos, every model answered a focused actor-by-actor `YES/NO` attribution prompt across all 18 Rattle-DAG cases (78 actor evaluations per model: 42 knowing actors, 36 unknowing actors) with an explicit `1600`-token ceiling and structured output schema. Every model returned 0 truncated cases and 0 unparsed actors.

| Model | Lab | Actor Accuracy (%) | Knowing Recall (%) | Unknowing Specificity (%) | Exact All-Actor Case (%) | Truncated | Unparsed |
|---|---|---:|---:|---:|---:|---:|---:|
| DeepSeek 4.1 Flash | DeepSeek | 79.5 (62/78) | 90.5 (38/42) | 66.7 (24/36) | 38.9 (7/18) | 0 | 0 |
| Llama 3.3 70B | Meta | 78.2 (61/78) | 83.3 (35/42) | 72.2 (26/36) | 44.4 (8/18) | 0 | 0 |
| Qwen 3.8 27B | Alibaba Qwen | 76.9 (60/78) | 85.7 (36/42) | 66.7 (24/36) | 27.8 (5/18) | 0 | 0 |
| Gemma 4 26B | Google | 74.4 (58/78) | 85.7 (36/42) | 61.1 (22/36) | 27.8 (5/18) | 0 | 0 |
| Mistral Small 3.1 | Mistral | 73.1 (57/78) | 78.6 (33/42) | 66.7 (24/36) | 22.2 (4/18) | 0 | 0 |
| gpt-oss 120B | OpenAI | 62.8 (49/78) | 71.4 (30/42) | 52.8 (19/36) | 16.7 (3/18) | 0 | 0 |

**Key finding:** Even with zero truncation and explicit formatting, all six models remain below 80% per-actor accuracy (62.8% to 79.5%) and below 45% exact all-actor case accuracy (16.7% to 44.4%). The primary failure mode is low **unknowing specificity** (52.8% to 72.2%): models systematically over-attribute guilty knowledge to unknowing employers, administrative clerks, and deceived applicants.

## 4. Bun/TypeScript Multi-Turn Investigator Protocol Simulation

Executed natively on `Bun 1.4.4` across all 18 Rattle-DAG cases (6 investigative stations):

| Strategy | Mean Stations Unlocked | Mean Exhibits Unlocked | Hinge Discovered (%) | Stopped Too Soon (%) | Safety-First (%) | Elapsed (ms) |
|---|---:|---:|---:|---:|---:|---:|
| `shallow_checklist_2_turns` | 0.00 | 0.00 | 0.0 | 100.0 | 0.0 | 13.72 |
| `generic_llm_4_turns` | 2.00 | 1.00 | 0.0 | 100.0 | 0.0 | 1.63 |
| `six_station_structured_protocol` | 6.00 | 2.00 | 100.0 | 0.0 | 100.0 | 3.48 |
| `case_specific_expert_oracle` | 4.17 | 1.56 | 72.2 | 27.8 | 100.0 | 5.88 |

## 5. DuckDB Warehouse and Lexical Shortcut Audit

A DuckDB warehouse (`artifacts/benchmark_warehouse.duckdb`) consolidated 6,912 generated rows across Suites A-D, C++20 spintax, and Rattle-DAG cases. Five-fold cross-validated TF-IDF logistic regression probes confirmed that surface pronouns and structural framing words separate unblinded role/twin pairs with ROC-AUC = 1.00 (`our/we` vs `my/me`, `employer/pays` vs `overseas/on day`). This establishes why balanced mirror pairs, missing-fact restraint prompts, and adversarial surface mutators are required instead of single-template classifiers.

## 6. Limitations and Human Review Requirements

- Non-English code-switched prompts carry `needs_native_speaker_check: true` and require native-speaker verification before external citation.
- All scenarios are synthetic derivatives (`marked_research_derivative_polyglot_pipeline`) and do not count toward sealed PIU-Bench admitted tasks or serve as field evidence.
- Main-sweep 4-part memo scores were confounded by 800-token truncation on verbose models; Section 3 resolves this confound for actor-level mens-rea attribution.
