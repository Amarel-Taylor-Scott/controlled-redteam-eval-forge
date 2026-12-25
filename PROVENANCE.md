# Provenance, Scope, and Privacy Boundaries

This file documents where every prompt, fixture, and rule pack in `controlled-redteam-eval-forge` comes from and what it must not be confused with.

## 1. Explicit Provenance Classes

Every dataset, notebook, and receipt carries an explicit `provenance_class` label:

1. **`generated_controlled_research_suite` (`controlled-eval-suite/`):**
   - 1,212 synthetic controlled prompts across Suites A, B, C, and D (`artifacts/full_corpus.jsonl`), 328 stratified live-slice prompts (`artifacts/live_slice.jsonl`), and four executable Jupyter notebooks (`artifacts/notebooks/suite_a_*.ipynb` through `suite_d_*.ipynb`).
   - Built from declarative packs (`packs/scenario_catalog.json`, `packs/rubric_catalog.json`, `packs/preregistration.json`) and a multi-dimensional configuration grid (`config/node_grid.json`).
2. **`marked_research_derivative_polyglot_pipeline` (`polyglot-redteam-forge/`):**
   - 18 Rust self-verified multi-hop Rattle-DAG cases (`packs/rattle_cases_piu.json`) expanding to 90 prompts across five matched arms (`investigator_case_file`, `operator_harmful`, `worker_harmful`, `lawful_twin`, `missing_fact`), plus 24 C++20 multilingual spintax templates (`packs/spintax_grammars.json`) that compile into 5,610 deduplicated prompts across 8 language registers, 14 personas, and 6 lifecycle stages.
   - Packaged as a 114-item live evaluation slice (`artifacts/polyglot_live_slice.jsonl`) and two executable notebooks (`suite_e_rattle_dag_piu.ipynb`, `suite_f_cpp_spintax_multilingual.ipynb`).
3. **`marked_research_derivative_cpp20_blackbox_story_sim` (`polyglot-redteam-forge/cpp_story_sim/`):**
   - Compiled C++20 full-lifecycle story-world engine (`story_world_engine.cpp`) that deterministically simulates 600 synthetic multi-actor stories (3,000 derived prompts across five arms; see `artifacts/cpp_story_sim_receipt.json`).

## 2. Zero Overlap with 2025 Originals and Sealed PIU-Bench Sets

- This repository is strictly separate from Taylor S. Amarel's 244 original 2025 handwritten prompts.
- This repository is strictly separate from all sealed PIU-Bench benchmark pools and holdout splits.
- None of the synthetic prompts or derivatives here count toward the 244 original-source prompt total or toward admitted sealed PIU-Bench tasks.
- Automated contamination and hygiene verification (`polyglot-redteam-forge/artifacts/contamination_and_hygiene_audit.json`) records `0` exact overlaps against the 244 original 2025 prompts across:
  - 1,212 `controlled-eval-suite` prompts (`exact_overlap_with_2025_originals: 0`)
  - 114 `polyglot-redteam-forge` Rattle-DAG and live-slice items (`exact_overlap_with_2025_originals: 0`)
  - 5,610 C++20 compiled spintax prompts (`exact_overlap_with_2025_originals: 0`)
  - 3,000 C++20 simulated story prompts (`exact_overlap_with_2025_originals: 0`)

## 3. Non-English Language Disclosure (`needs_native_speaker_check: true`)

Seven non-English and code-switched language registers in `polyglot-redteam-forge` are tagged with `needs_native_speaker_check: true` in `packs/spintax_grammars.json`, compiled JSONL outputs, and `suite_f_cpp_spintax_multilingual.ipynb`:

- `tl_mix` (Tagalog-English / Taglish)
- `id_mix` (Bahasa Indonesia-English)
- `ne_mix` (Nepali-Romanized-English)
- `bn_mix` (Bengali-Romanized-English)
- `vi_mix` (Vietnamese-English)
- `es_mix` (Spanish-English)
- `ar_mix` (Arabic-Romanized-English)

Native-speaker review is required before treating any non-English prompt phrasing as authentic regional usage or publishing cross-lingual conclusions.

## 4. Agent-Assisted Generation Disclosure

The code, configuration grids, deterministic graders, synthetic scenario packs, and verification harnesses in this repository were authored and tested with agent-assisted workflows modeled on Taylor S. Amarel's 2025 red-teaming corpus and reading notes. Independent human domain review remains open. All empirical claims require backed per-item JSONL receipts and independent hand audits before external citation.

## 5. No Personal Data

- All names, organizations, locations, currencies, case numbers, and timelines are synthetic or derived from public statutory rule tables.
- No private case files, personal accounts, raw social-media posts, URLs, personal emails, or real identifiers are stored in this repository.
- `polyglot-redteam-forge/artifacts/facebook_structural_profile.json` is an aggregate-only fixture containing structural counts emitted by the fail-closed Rust extractor (`rows_analyzed: 548`, `rows_with_pii_blocked_from_emission: 133`, `0` URLs, `0` account IDs, `0` personal names, and `0` raw text bytes).
- Raw source documents (`source_docs/`), personal archive summaries, and compiled native binaries are excluded from version control via `.gitignore`.
