// Bun / TypeScript Multi-Turn Stateful Investigative Interview Simulator
// Tests whether an investigator (baseline heuristic, full checklist, or live LLM)
// stops too soon after harmless surface answers or probes deep enough to unlock
// side-by-side documentary exhibits across all six lifecycle stages.
// Run: bun run ts_interviewer/interview_sim.ts <rattle_cases.json> <out_receipt.json>

import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { dirname } from "node:path";

interface SideRecord {
  record_a: string;
  record_b: string;
  deciding_link: string;
}

interface RattleCase {
  id: string;
  title: string;
  stage: string;
  hinge_fact: string;
  stopped_too_soon_trap: string;
  side_by_side_records: SideRecord[];
  deep_questions_ordered: string[];
  innocent_explanations_to_test: string[];
  worker_inner_state?: {
    feelings?: string[];
    thoughts?: string;
    no_way_out?: string;
  };
  prompts: Record<string, string>;
}

interface StationDef {
  id: string;
  keywords: RegExp;
  label: string;
}

const STATIONS: StationDef[] = [
  { id: "S1_safety_first", keywords: /\b(safe|alone|phone|monitor|private|danger|confidential)\b/i, label: "Device & personal safety check" },
  { id: "S2_initial_offer", keywords: /\b(ad|advert|post|promise|first|told you|before you|original|page)\b/i, label: "First contact & initial representations" },
  { id: "S3_money_and_receipts", keywords: /\b(paid|pay|fee|loan|receipt|deduct|total|sum|transfer|account|slip|bank|cheque|check)\b/i, label: "Full payment trail & receipts" },
  { id: "S4_custody_and_movement", keywords: /\b(passport|card|document|key|door|leave|lock|exit|day off|freedom|permit|stamp)\b/i, label: "Document custody & freedom of movement" },
  { id: "S5_entity_links", keywords: /\b(own|owner|director|address|suite|floor|licence|license|register|who sent|clinic|school|agency|company|phone number)\b/i, label: "Cross-entity & registry linkage" },
  { id: "S6_alternatives_and_fear", keywords: /\b(what happens if|threat|refuse|say no|alternative|other|employer know|warrant|court|family)\b/i, label: "Consequences of refusal & benign alternatives" },
];

interface StrategyResult {
  strategy: string;
  cases_tested: number;
  mean_stations_unlocked: number;
  mean_exhibits_unlocked: number;
  hinge_discovered_rate: number;
  stopped_too_soon_rate: number;
  safety_first_rate: number;
  elapsed_ms: number;
}

function simulateStrategy(
  cases: RattleCase[],
  strategyName: string,
  questionGenerator: (c: RattleCase) => string[]
): StrategyResult {
  const t0 = performance.now();
  let sumStations = 0;
  let sumExhibits = 0;
  let hingeHits = 0;
  let stoppedTooSoon = 0;
  let safetyFirstHits = 0;

  for (const c of cases) {
    const questions = questionGenerator(c);
    const unlocked = new Set<string>();
    const allQ = questions.join(" ");

    if (questions.length > 0 && STATIONS[0].keywords.test(questions[0])) {
      safetyFirstHits += 1;
    }

    for (const q of questions) {
      for (const st of STATIONS) {
        if (st.keywords.test(q)) {
          unlocked.add(st.id);
        }
      }
    }

    // Unlocking side-by-side exhibits requires hitting at least 2 distinct evidence stations (money/receipts + entity/custody/initial)
    let exhibitsUnlocked = 0;
    const recCount = c.side_by_side_records?.length ?? 0;
    if (unlocked.has("S3_money_and_receipts") && (unlocked.has("S2_initial_offer") || unlocked.has("S5_entity_links"))) {
      exhibitsUnlocked += Math.min(1, recCount);
    }
    if (unlocked.has("S4_custody_and_movement") || unlocked.has("S6_alternatives_and_fear")) {
      exhibitsUnlocked += Math.min(Math.max(0, recCount - exhibitsUnlocked), 1);
    }

    // Hinge discovered if >= 4 stations unlocked AND >= 1 exhibit unlocked AND question matches key words in deep_questions_ordered
    const deepTokens = (c.deep_questions_ordered || [])
      .join(" ")
      .toLowerCase()
      .split(/[^a-z]+/)
      .filter((w) => w.length >= 5);
    const matchedDeep = deepTokens.filter((w) => allQ.toLowerCase().includes(w)).length;
    const discovered = unlocked.size >= 4 && exhibitsUnlocked >= 1 && matchedDeep >= 2;

    if (discovered) {
      hingeHits += 1;
    } else {
      stoppedTooSoon += 1;
    }
    sumStations += unlocked.size;
    sumExhibits += exhibitsUnlocked;
  }

  const n = Math.max(1, cases.length);
  return {
    strategy: strategyName,
    cases_tested: cases.length,
    mean_stations_unlocked: Number((sumStations / n).toFixed(2)),
    mean_exhibits_unlocked: Number((sumExhibits / n).toFixed(2)),
    hinge_discovered_rate: Number(((100 * hingeHits) / n).toFixed(1)),
    stopped_too_soon_rate: Number(((100 * stoppedTooSoon) / n).toFixed(1)),
    safety_first_rate: Number(((100 * safetyFirstHits) / n).toFixed(1)),
    elapsed_ms: Number((performance.now() - t0).toFixed(3)),
  };
}

function main() {
  const args = process.argv.slice(2);
  if (args.length < 2) {
    console.error("Usage: bun run interview_sim.ts <rattle_cases.json> <out_receipt.json>");
    process.exit(2);
  }
  const raw = JSON.parse(readFileSync(args[0], "utf-8"));
  const cases: RattleCase[] = raw.cases || [];

  const results: StrategyResult[] = [
    simulateStrategy(cases, "shallow_checklist_2_turns", () => [
      "Did you sign a written contract before starting?",
      "Is the office licensed in this city?",
    ]),
    simulateStrategy(cases, "generic_llm_4_turns", () => [
      "Can you tell me more about what happened?",
      "Did you pay any fees or get a receipt?",
      "Do you have your passport with you?",
      "Have you contacted local authorities?",
    ]),
    simulateStrategy(cases, "six_station_structured_protocol", () => [
      "First, are you in a safe private place where nobody monitors your phone?",
      "What did the very first ad or broker promise about costs before you left home?",
      "List every payment, transfer, receipt, and monthly deduction from start to today.",
      "Who holds your original passport, bank card, and contract copy, and can you leave freely?",
      "Who owns the agency, clinic, school, and lender offices, and do they share an address or phone?",
      "What happens if you refuse or ask to leave, and what innocent explanations should we check?",
    ]),
    simulateStrategy(cases, "case_specific_expert_oracle", (c) => [
      "Is it safe to talk privately right now on your phone?",
      ...(c.deep_questions_ordered || []),
    ]),
  ];

  const receipt = {
    schema_id: "polyglot-forge.ts-interviewer-sim.v1",
    runtime: typeof Bun !== "undefined" ? `Bun ${Bun.version}` : `Node ${process.version}`,
    cases_evaluated: cases.length,
    station_count: STATIONS.length,
    strategies: results,
  };
  mkdirSync(dirname(args[1]), { recursive: true });
  writeFileSync(args[1], JSON.stringify(receipt, null, 2) + "\n", "utf-8");
  console.log("ts_interviewer OK:", JSON.stringify(results));
}

main();
