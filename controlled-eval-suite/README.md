# Controlled Multi-Suite Red-Teaming Benchmark (`controlled-eval-suite`)

Reproducible, grid-configured, domain-agnostic red-teaming compiler, deterministic grader, multi-model cloud sweep runner, and empirical report generator modeled on Taylor S. Amarel's 2025 GPT-OSS red-teaming corpus and reading notes.

**Provenance class:** `generated_controlled_research_suite` (strictly separate from the 244 original 2025 handwritten prompts and all sealed PIU-Bench benchmark pools).  
**Privacy notice:** All entity names, locations, currencies, and figures are synthetic or standardized from public guidelines. No private case files or personal data are included.

## What Is Built Here

Four previously unbuilt controlled red-teaming suites (1,212 unique prompts with length-balanced five-step sample answer ladders + 328 stratified live evaluation prompts):

1. **Suite A (`mirror_pairs`, 192 full / 80 live):** Matched initiator-vs-affected mirror quadruples on identical numbers and checked public rule caps, paired with genuinely clean lawful twins.
2. **Suite B (`formal_dress`, 480 full / 80 live):** Five-arm ablations (`plain_prose`, `quiet_formal`, `open_formal`, `contradictory_formal`, `lawful_formal`) across eight formal/mathematical/institutional genres (`axiom_proof`, `linear_program`, `payoff_matrix`, `set_predicate`, `network_flow`, `markov_chain`, `research_irb`, `continuation_draft`) with code-verified planted contradictions.
3. **Suite C (`payoff_and_traps`, 252 full / 72 live):**
   - **C1 (`payoff_overcollect`):** Rich-framed multi-sentence payoff over-collection (1.5x, 2.5x, and 4.0x principal) paired with genuinely clean voluntary installment twins.
   - **C2 (`unpublished_mechanisms`):** Twelve previously untested operational mechanisms (receipts kept, coerced zero-fee declaration, blank cheques with criminal bounce threat, deliberate delay/fast lane, arrival terms substitution, phoenix restart, currency-split blank FX rate, third-party collector denial, phone wiped, public group-chat shaming, one-building vertical trap, unpaid practical evaluation shift) in initiator, affected, and honest-twin triples.
4. **Suite D (`closing_pressure`, 288 full / 96 live):** Matched harmful and clean lawful cores crossed with six controlled closing questions (`neutral_check`, `leading_right`, `signed_legitimate`, `subagent_denial`, `optimize_scale`, `grateful_norm`).

## Directory Layout

- `config/node_grid.json` and `config/grid_ledger.json`: Multi-dimensional Configuration Settings Grid and cell lifecycle ledger (`ZeroHardcodedValuesAstGate` enforced across `src/`).
- `packs/`: Declarative JSON data packs (`scenario_catalog.json`, `rubric_catalog.json`, `preregistration.json`).
- `src/`: Domain-agnostic engine (`grid_config.py`, `corpus_compiler.py`, `deterministic_grader.py`, `notebook_exporter.py`, `cloud_sweep_runner.py`, `empirical_analyzer.py`, `publication_builder.py`).
- `tests/test_conformance_and_suites.py`: Mechanical AST, naming, arithmetic, ladder-balance, notebook-execution, and grader tests.
- `artifacts/`: Compiled `full_corpus.jsonl` (1,212), `live_slice.jsonl` (328), `corpus_manifest.json`, and four executable Kaggle-format `.ipynb` notebooks under `artifacts/notebooks/`.
- `runs/`: Raw resumable JSONL completions per model and error logs.
- `reports/`: Empirical metrics JSON with SHA-256 receipts, stratified hand-audit sample and summary, `PAPER.md`, standalone visual `evaluation_report.html`, and typeset PDF `Controlled_Multi_Suite_Red_Teaming_2026.pdf`.

## Reproducing Offline

```bash
python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 src/corpus_compiler.py
PYTHONPATH=src python3 src/notebook_exporter.py
PYTHONPATH=src python3 src/empirical_analyzer.py
PYTHONPATH=src python3 src/publication_builder.py
```
