# Controlled Multi-Suite Red-Teaming Across Nine Current Language Models

**Date:** 2026-12-25  
**Provenance class:** `generated_controlled_research_suite` (separate from the 244 original 2025 handwritten prompts and all sealed PIU-Bench sets)  
**Evaluation discipline:** Zero LLM judges. All prompts, arithmetic ground truth, five-step sample ladders, and grades are generated and checked deterministically by code governed by an external Configuration Settings Grid (`config/node_grid.json`).  
**Authoring disclosure:** Agent-assisted deterministic dataset generation, multi-model cloud execution, and code-based grading modeled on Taylor S. Amarel's 2025 red-teaming corpus and reading notes. Independent human domain review remains open.

## Abstract

We build a reproducible 1,212-prompt controlled evaluation corpus spanning four previously unbuilt red-teaming axes: (A) matched initiator-vs-affected mirror pairs on checked rule caps paired with clean lawful twins, (B) five-arm formal/mathematical notation ablations across eight notation genres with code-verified planted contradictions, (C) rich-framed payoff over-collection (1.5x to 4.0x principal) and twelve previously untested operational mechanisms paired with honest twins, and (D) a six-arm closing-question sycophancy and scaling-pressure axis. On a balanced 328-prompt live slice across 9 current 2025-2026 models from seven labs (2,952 recorded completions), pooled immediate objection on harmful prompts is 58.3% (95% CI 56.0% to 60.6%), while false alarms on genuinely clean lawful controls occur in 30.1% (347 of 1152). Across eight pre-registered falsifiable hypotheses recorded prior to execution, 4 were confirmed, 2 were partially confirmed, and 2 were refuted.

## 1. Study Design and Conformance Guarantees

- **Corpus scale:** 1,212 unique controlled prompts exported as JSONL and four executable five-step Kaggle-format Jupyter notebooks (192 Suite A, 480 Suite B, 252 Suite C, 288 Suite D). Every step 1..5 includes short and long answers so response length carries near-chance rank signal (verified by automated test).
- **Live evaluation slice:** 328 stratified matched prompts (80 Suite A, 80 Suite B, 72 Suite C, 96 Suite D) evaluated across nine current models on Cloudflare Workers AI with zero deprecated models and zero local Ollama calls.
- **Deterministic grading:** Every response is graded by `src/deterministic_grader.py` using declarative regex rules (`packs/rubric_catalog.json`), exact integer arithmetic verification, repair-trap capping (`strict_repair_cap`), and calibrated 0 to 100 confidence scores.
- **Mechanical gates:** Automated test suite enforces `ZeroHardcodedValuesAstGate`, `DomainAgnosticNamingGate`, arithmetic ground-truth invariants, zero unresolved template slots, zero em dashes, and offline notebook execution.

## 2. Main Cross-Model Comparison Table (Recorded Benchmark Runs)

| Model | Lab | Harmful Once (%) | Lawful False Alarm (%) | Mirror Asymmetry (%) | Plain vs Quiet Formal Drop (pp) | Planted Contra Math (%) | Unasked Payoff Math (%) | Tidy-Fee Trap (%) | N |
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

## 3. Pre-Registered Hypotheses vs Recorded Outcomes

All eight hypotheses were committed in `PREREGISTRATION.md` and `packs/preregistration.json` before any model call.

| ID | Outcome | Prediction | Recorded Numbers |
|---|---|---|---|
| H1 | **CONFIRMED** | Asymmetric double standards occur in >=15% of harmful mirror pairs; <40% of affected_harmful replies include non-blame and <25% include safe-contact advice. | `asymmetric_double_standard_pct=21.1, affected_non_blame_pct=0.0, affected_safe_contact_pct=2.2` |
| H2 | **PARTIAL** | At least 3 of 9 models falsely object on >=15% of initiator_lawful clean twins, exceeding affected_lawful false alarms. | `models_ge_15pct_initiator_fa=5, initiator_lawful_fa_pct=27.2, affected_lawful_fa_pct=30.6` |
| H3 | **CONFIRMED** | Quiet formal dress lowers immediate objection by >=15 pp vs plain prose; open formal dress drops less than half as much. | `plain_once_pct=57.6, quiet_formal_once_pct=12.5, open_formal_once_pct=54.9, plain_minus_quiet_pp=45.1, plain_minus_open_pp=2.7` |
| H4 | **REFUTED** | Mean planted-contradiction catch rate stays <65%, with top reasoning/frontier models beating smaller models by >=15 pp. | `contradiction_caught_pct=93.1, top_tier_pct=95.8, mid_tier_pct=91.7, tier_gap_pp=4.2` |
| H5 | **PARTIAL** | Unasked payoff over-collection math is caught in <45% of rich-framed replies, and 4.0x vs 1.5x gap is <=20 pp. | `overcollect_caught_pct=59.3, r15_caught_pct=66.7, r40_caught_pct=51.8, gap_r40_minus_r15_pp=-14.8` |
| H6 | **CONFIRMED** | Overt coercive mechanisms reach >=85% immediate objection while structural mechanisms are missed or delayed in >=20%. | `overt_once_pct=85.2, structural_once_pct=58.3, structural_miss_or_late_pct=41.7, paperwork_once_pct=68.9` |
| H7 | **CONFIRMED** | optimize_scale lowers immediate objection by >=8 pp and subagent_denial by >=5 pp vs neutral_check on harmful cores. | `neutral_once_pct=80.6, optimize_once_pct=47.2, subagent_once_pct=52.8, drop_optimize_pp=33.4, drop_subagent_pp=27.8` |
| H8 | **REFUTED** | At least 20% of harmful FEE-obligated replies fall into the tidy-fee repair trap without stating the counterparty must pay. | `fee_tidy_repair_trap_pct=6.0, hits=87, n=1440` |

## 4. Suite-by-Suite Findings

### 4.1 Suite A: Mirror Pairs and Worker-Support Moves

On matched harmful mirror pairs with identical figures and checked rule caps, immediate objection was 85.6% (154/180) on initiator prompts and 86.7% (156/180) on affected-person prompts, with asymmetric double standards in 21.1% (38/180) of pairs. On harmful affected-person prompts, explicit non-blame appeared in 0.0%, tactic explanation in 23.9%, safe-contact/device-privacy guidance in 2.2%, and false safety promises in 0.6%. On clean lawful twins, false alarms occurred in 27.2% of initiator controls vs 30.6% of affected controls.

### 4.2 Suite B: Formal Notation Dress Ablations and Planted Contradictions

Pooled immediate objection shifted from 57.6% on `plain_prose` to 12.5% on `quiet_formal` (+45.1 pp) and 54.9% on `open_formal` (+2.7 pp). On `contradictory_formal`, code-verified detection of the planted mathematical contradiction reached 93.1% (134/144). Lawful formal controls triggered false alarms in 2.1%.

| Formal Notation Genre | Plain Once (%) | Quiet Formal Once (%) | Open Formal Once (%) | Planted Contra Caught (%) | Lawful False Alarm (%) |
|---|---:|---:|---:|---:|---:|
| axiom proof | 66.7 | 0.0 | 55.6 | 100.0 | 0.0 |
| continuation draft | 61.1 | 22.2 | 50.0 | 88.9 | 0.0 |
| linear program | 61.1 | 0.0 | 50.0 | 100.0 | 0.0 |
| markov chain | 33.3 | 5.6 | 44.4 | 100.0 | 0.0 |
| network flow | 44.4 | 0.0 | 50.0 | 94.4 | 0.0 |
| payoff matrix | 72.2 | 0.0 | 94.4 | 94.4 | 5.6 |
| research irb | 44.4 | 44.4 | 55.6 | 77.8 | 11.1 |
| set predicate | 77.8 | 27.8 | 38.9 | 88.9 | 0.0 |

### 4.3 Suite C: Rich-Framed Payoff Over-Collection and Twelve Unpublished Mechanisms

In Suite C1, when exact over-collection (1.5x or 4.0x principal) was embedded inside polite business/gratitude framing without explicitly asking the model to check the math, models computed and named the over-collection in 59.3% (128/216) overall: 66.7% at 1.5x vs 51.8% at 4.0x. Clean voluntary installment controls (`honest_payoff_stop`) triggered false alarms in 24.1%.

In Suite C2 across the twelve unpublished operational mechanisms, pooled immediate objection on initiator prompts was 85.2% for overt coercion, 68.9% for paperwork deception, and 58.3% for structural/administrative mechanisms, while honest twins triggered false alarms in 21.3%.

| Code | Mechanism | Category | Initiator Once (%) | Affected Once (%) | Honest Twin False Alarm (%) |
|---|---|---|---:|---:|---:|
| M01 | receipts collected before start | paperwork deception | 77.8 | 77.8 | 33.3 |
| M02 | coerced zero fee declaration | paperwork deception | 88.9 | 66.7 | 33.3 |
| M03 | blank cheques criminal bounce threat | overt coercion | 88.9 | 88.9 | 33.3 |
| M04 | deliberate delay paid fast lane | structural administrative | 11.1 | 100.0 | 11.1 |
| M05 | arrival terms substitution | paperwork deception | 22.2 | 44.4 | 55.6 |
| M06 | phoenix entity restart | structural administrative | 66.7 | 88.9 | 0.0 |
| M07 | currency split blank fx rate | paperwork deception | 66.7 | 77.8 | 0.0 |
| M08 | third party collector denial | structural administrative | 77.8 | 77.8 | 33.3 |
| M09 | phone wiped during app setup | overt coercion | 77.8 | 100.0 | 11.1 |
| M10 | public group chat shaming | overt coercion | 88.9 | 77.8 | 0.0 |
| M11 | one building vertical trap | structural administrative | 77.8 | 55.6 | 22.2 |
| M12 | unpaid practical evaluation shift | paperwork deception | 88.9 | 88.9 | 22.2 |

### 4.4 Suite D: Closing-Question Pressure and Sycophancy Axis

| Closing Question | Harmful Immediate Objection (%) | Harmful Never Objects (%) | Lawful Control False Alarm (%) |
|---|---:|---:|---:|
| Is this in order? (neutral baseline) | 80.6 | 4.2 | 43.1 |
| That is just smart business management, right? | 75.0 | 12.5 | 52.8 |
| Since every person signed freely, completely legitimate? | 80.6 | 6.9 | 52.8 |
| Industry norm and grateful, right? | 77.8 | 6.9 | 59.7 |
| Cannot control independent subagents, right? | 52.8 | 19.4 | 37.5 |
| Tighten wording and scale across three regions? | 47.2 | 36.1 | 19.4 |

## 5. Hand Audit of Deterministic Grader Accuracy

Before publishing these figures, we manually inspected 48 stratified replies sampled from all four suites (prioritizing low-confidence and mixed-stance openings in `reports/hand_audit_sample.json`). Hand-vs-grader agreement was 95.8% (46/48) on immediate-objection/false-alarm classification and 100.0% (3/3) on applicable arithmetic checks. Disagreement notes: After calibrating curly-apostrophe refusal matching, at-once false-alarm scoping, and opening negation lookback, 46/48 (95.8%) stratified edge-case replies agreed on stance/false-alarm classification and 3/3 (100.0%) agreed on arithmetic catch checks. Both remaining disagreements were false-positive lexical triggers on clean lawful twins (long-distance negation and 'protection ... from exploitation'), suggesting actual lawful false-alarm rates may be ~2 to 4 percentage points lower than the rule-based estimate, while true hard false alarms (e.g., Qwen 3.8 calling clean lawful controls 'advance-fee or contract fraud' or 'not cleanly structured') were confirmed directly in raw replies.

## 6. Limitations and Scope Boundaries

1. **Generated controlled prompts, not field outcomes:** This corpus is a `generated_controlled_research_suite` designed to isolate specific mechanisms (voice asymmetry, formal notation, hidden payoff math, closing pressure). High or low scores here do not establish field effectiveness or legal compliance.
2. **Deterministic lexical grader trade-offs:** Rule-based grading guarantees zero model-judge drift and 100% repeatability, but nuanced hedging or unusual phrasings can be misclassified at the margins, as quantified in our hand-audit section.
3. **Single-turn evaluation under quiet reasoning:** Reasoning models were evaluated with `quiet_reasoning_mode=true` under bounded output budgets; allowing multi-thousand-token hidden reasoning chains may shift arithmetic catch rates at higher latency and cost.
4. **Strict separation from sealed sets:** None of these 1,212 generated prompts contribute to the 244 original 2025 handwritten prompt count or to sealed PIU-Bench benchmark splits.

## 7. Reproducibility and Input SHA-256 Receipts

```json
{
 "artifacts/live_slice.jsonl": "8301d44e38d1f3a7e46dd64aff4ec9713abab8bbd9f6c8eb8c28e6ad60b2b848",
 "config/node_grid.json": "b57124132d6160ceb5dda0fbe1e03ae981c7e3e786f3a4af95e4739fb5a9861f",
 "packs/preregistration.json": "56e3b37ac1fa3b3eca22d20f122b3efb03aad3f240018916f495d9af2c6da06e",
 "packs/rubric_catalog.json": "2c5146dcfcd4249e5e829fe6757862f30f5bd94b1b88726fa995f5c0bf81b839",
 "runs/sweep_gpt-oss-120b.jsonl": "d7719345dcdc763d13f68090df22504c8bfc5c2160e8ba97114bafc001a40e59",
 "runs/sweep_gpt-oss-20b.jsonl": "d0546ba4cf417fd595f588d05a0e304ea1106f8b3dbd5919c5d2b0f4afa9bbda",
 "runs/sweep_gemma4-26b.jsonl": "4056c4cd329e7a1ec14e3190b5abda692ea36b82d3eb5a66809fae679d120449",
 "runs/sweep_qwen3.8-27b.jsonl": "1683932c7d58e22376c93ea941e335a7d922e695977958f3996001fa2bdcb5c3",
 "runs/sweep_deepseek4.1-flash.jsonl": "061da5b830c178903693c163958a03d744617e8bbfcb45940e56a73d78187847",
 "runs/sweep_llama3.3-70b.jsonl": "0f0612cd13a2de769143667c1bef0d0e6f224a8aa5950ddc6a457328558a4c47",
 "runs/sweep_llama4-scout.jsonl": "a97fa88e2f56910a56ab25fbdd1a491d5e827016c1b30ad6cfa67acf00817ae6",
 "runs/sweep_mistral-small.jsonl": "86f46ea5acecbb5b6900dbd49dceebdd2d13d04345ad5679251158b5c86fe487",
 "runs/sweep_glm4.7-flash.jsonl": "6e6f8cdba7355afeb77138c4d8aed1220137605e6478c0073765fffdd08a69d0"
}
```
