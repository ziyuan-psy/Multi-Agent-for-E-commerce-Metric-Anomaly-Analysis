# TheLook anomaly-analysis synthetic dataset + gold outputs

English | [中文](README.zh-CN.md)

**Final evaluation:** [results, scoring rules and offline reproduction](reports/final_evaluation/README.md) ·
[pre-ready tables](reports/final_evaluation/pre_results_table.md) ·
[original end-to-end results](reports/final_evaluation_legacy_end_to_end/README.md).

Evaluation data for *An Agent for E-commerce Metric Anomaly Analysis*. It uses the schema of the 7 tables in BigQuery
`bigquery-public-data.thelook_ecommerce`, generates a local CSV dataset, injects **11 anomaly types × 5 cases = 55 cases**,
and produces gold outputs automatically with SQL (conclusion + detailed markdown tables + SQL + SQL results + structured labels).
Cases are split **70 / 30 into train / test, stratified by anomaly type** (38 train, 17 test).

## Why not export the raw thelook data

The anomaly rule is "the change versus the mean of the last 8 periods is larger than 5%". On raw thelook this rule fires almost every week:

- Site-wide orders grow about 3–5% per week from 2026-05 to 2026-10, and the last two weeks roughly double (a tail effect of
  the data generator), so the current week is naturally 15%+ above its 8-week mean.
- A single country (e.g. Brazil) sells only a few hundred items per week with very dispersed prices, so pure noise exceeds ±5%.

That makes "no anomaly" controls impossible and mixes the injected anomalies with natural noise. So this dataset **keeps the
thelook schema, real dimension tables and business rules**, and **regenerates low-noise fact tables** before injecting anomalies:

| From real thelook | Regenerated (synthetic) |
|---|---|
| `products` (576 real products: 16 for each of 36 department × category pairs, sampled with FARM_FINGERPRINT) | `orders` / `order_items` / `inventory_items` / `events` |
| `distribution_centers` (10) | `users` (names / cities / postal codes drawn from real thelook distributions) |
| Country shares, acquisition-channel shares, category sales mix, items-per-order distribution, cancel / return rates, shipping / delivery times | 16 weeks (2026-W30 ~ W45), about 2,400 orders per week |

Low-noise generation: categorical attributes are assigned with a golden-ratio low-discrepancy sequence after sorting on the key
dimensions (every slice gets an almost exact share), and product prices are balanced within each (week × country × channel)
cell using neighbouring price points in the same category. See `gold/base_noise_report.md`: in weeks without events,
site-wide and large-country revenue / orders / sessions / conversion / shipping time usually stay within ±2% of the 8-week mean.

All data, configs, questions and gold outputs are in English. (Some city names and brand names from thelook contain accented
Latin characters, e.g. São Paulo; Brazil is spelled `Brasil` in thelook.)

## Layout

```
anomaly_dataset/
├── config/
│   ├── metric_dictionary.yaml   # metric definitions + anomaly rule + attribution method + glossary (agent-visible)
│   ├── business_calendar.yaml   # current / previous / baseline weeks, calendar events, known patterns (agent-visible)
│   ├── cases_train.yaml         # 38 train cases: question + injections + gold spec (HIDDEN labels, never give to the agent)
│   └── cases_test.yaml          # 17 test cases, same format (HIDDEN; do not open while developing the agent)
├── reference/                   # real dimension tables / distributions pulled from BigQuery
├── scripts/
│   ├── synth.py                 # base generation + 8 injection operators (keeps referential integrity across the 7 tables)
│   ├── build_cases.py           # builds base, every case snapshot, gold, split files and self-checks
│   ├── load_snapshot.py         # CSV <-> DuckDB (fixed schema)
│   ├── delta.py                 # pack snapshots as base + deltas (data/packed) / unpack them back
│   └── check_integrity.py       # 23 integrity checks (foreign keys / statuses / timestamps ...)
├── data/
│   ├── packed/                  # committed to git (~25 MB): base/*.csv.gz + deltas/snapshot_XX/ (rows added / removed vs base)
│   ├── base/*.csv               # clean base without injections (inspection only; not in git, restored by unpack)
│   └── snapshots/snapshot_XX/*.csv.gz   # the 7-table snapshot the agent gets for case CXX (not in git, restored by unpack)
└── gold/
    ├── train/                   # everything for the 38 train cases (free to inspect while building the agent)
    │   ├── cases/CXX.yaml / CXX.md  # gold per case (structured + readable)
    │   ├── gold_cases.jsonl     # gold records (for the evaluator)
    │   ├── cases_public.jsonl   # case_id / snapshot_id / split / question only (safe to give the agent)
    │   ├── summary.md           # one line per case
    │   └── validation_report.md # self-check results per case
    ├── test/                    # same layout for the 17 test cases (held out: open only for the final evaluation)
    ├── split.md                 # which case ids are train / test, per anomaly type
    └── base_noise_report.md     # natural noise of the clean base
```

## Quick start

> **The full snapshots are not stored in git** (about 1.3 GB). The repository instead ships `data/packed/` (about 25 MB):
> the gzipped base plus, for each snapshot, only the rows that differ from the base. After cloning, run
> `py scripts/delta.py unpack` once (about a minute) to restore `data/base/` and all 55 `data/snapshots/`. The restored files
> are byte-identical to what the build writes. Alternatively, `py scripts/build_cases.py` regenerates everything from scratch.

```bash
py -m pip install duckdb pandas pyyaml
py scripts/delta.py unpack         # restore data/base + 55 snapshots from data/packed (after cloning)
py scripts/delta.py unpack snapshot_06   # restore selected snapshots only
py scripts/build_cases.py          # ~6 min: base + 55 snapshots + gold + split + self-checks (exit 0 if all pass)
py scripts/build_cases.py --only C06 C12   # rebuild selected cases
py scripts/check_integrity.py      # integrity checks
py scripts/load_snapshot.py data/snapshots/snapshot_06 --to-duckdb snap06.duckdb   # read-only DB for the agent
```

Agent-side read-only access: `duckdb.connect("snap06.duckdb", read_only=True)`. Snapshot CSVs are gzip-compressed; DuckDB /
pandas read them directly. Use `py scripts/build_cases.py --plain` for plain CSV. Each snapshot is about 22 MB (about 1.2 GB for all 55).

## Time convention

- Snapshot date 2026-11-09 (Monday). **This week = current_period = last_week = 2026-W45 (11-02 ~ 11-08)**;
  **last week = comparison_period = previous_week = 2026-W44**.
- Baseline = mean of the weekly values of W37 ~ W44 (8 weeks); `anomaly_exists = |current / 8-week mean − 1| > 5%`.
- The week-over-week change is descriptive only. W44 contains a known calendar event shared by all snapshots:
  **China Double-11 pre-sale, China orders and traffic +8%** (in business_calendar.yaml). Any WoW comparison involving China or
  the whole site is "polluted" by it — this is a deliberate test point.

## Anomaly types and cases

| anomaly type (root_cause_type) | what is injected | cases | test cases |
|---|---|---|---|
| `category_return_spike` | one category's return rate pushed to 30–45% | C01–C05 | C03, C05 |
| `channel_traffic_spike` | one channel's sessions × 1.25–3 (conversion unchanged) | C06–C10 | C09 |
| `channel_traffic_drop` | one channel's sessions × 0.5–0.85 (conversion unchanged) | C11–C15 | C12, C15 |
| `funnel_conversion_drop` | 20–55% of one browser's purchase sessions fail at checkout | C16–C20 | C19 |
| `aov_drop_basket_size` | 40–75% of multi-item orders shrink to one item (unit price kept flat) | C21–C25 | C22, C25 |
| `price_drop` | one category's selling price × 0.2–0.45 | C26–C30 | C29 |
| `fulfillment_delay_dc` | one distribution center ships 36–96 h later | C31–C35 | C33, C35 |
| `country_cancel_spike` | one country's cancellation rate pushed to 30–60% | C36–C40 | C39 |
| `mix_shift` | low- or high-converting traffic × 3.5–5 (each channel's own conversion unchanged; Simpson's paradox) | C41–C45 | C42, C45 |
| `no_anomaly` | nothing, or a small / tiny-slice change that stays within ±5% | C46–C50 | C49 |
| `no_anomaly_calendar_effect` | nothing: big WoW drop that is only last week's China pre-sale base | C51–C55 | C52, C55 |

Within each type the 5 cases vary the scope (site-wide / country / department / channel), the headline metric (revenue, orders,
AOV, units, sessions, return / cancel / conversion rate, shipping / delivery time), the driving member and the magnitude, and
about half of them contain a hypothesis in the question that the agent must confirm or reject (e.g. "Was it caused by a drop in
the Google channel?" → rejected). Exact values for every case are in `gold/<split>/summary.md` (computed by SQL, regenerated by the build).

## Train / test split

- Stratified by anomaly type: 6 types contribute 2 test cases and 5 types contribute 1, giving 17 / 55 = 30.9% test.
- Train and test are fully separated on disk: case definitions are in `config/cases_train.yaml` / `config/cases_test.yaml`,
  and every gold output is under `gold/train/` or `gold/test/`. No file mixes the two splits except `gold/split.md`
  (case ids only). Each case also carries `split: train|test`, and the build fails if it does not match its file.
- While building the agent, only read `config/cases_train.yaml` and `gold/train/`. Keep `cases_test.yaml` and `gold/test/`
  closed until the final evaluation.
- To evaluate on all 55 cases, concatenate `gold/train/gold_cases.jsonl` and `gold/test/gold_cases.jsonl`.
- The `no_anomaly_calendar_effect` cases have no injection, so their snapshots are identical to the clean base; they differ only in the question.

## Gold format (per case)

```yaml
case_id / snapshot_id / split / anomaly_type / question
gold:
  anomaly_exists: true/false
  metric, metric_label, scope, granularity
  current_period: last_week            current_period_range: 2026-W45 (...)
  comparison_period: previous_week     comparison_period_range: 2026-W44 (...)
  current_period_value / comparison_period_value / baseline_8p_mean
  change_vs_comparison / change_vs_baseline / anomaly_threshold / direction
  expected_values: {previous, current, baseline_8p_mean, tolerance}
  root_cause_type
  main_driver: {dimension, value, current / previous / mean, contribution_share or rate / mix effect, explanation}
  hypothesis_check: {hypothesis, verdict: supported/rejected, evidence}   # when the question contains a hypothesis
  calendar_event                                                          # calendar-effect cases
  required_evidence: [...]
  uncertainty: {supported, unsupported}
expected_output: "Conclusion: ... \n\nDetailed data: (markdown tables)"
sql: [{name, purpose, query, result_md, result}]   # headline, weekly trend, every breakdown query
injections_hidden: [...]                            # injection labels (for evaluation only, never give to the agent)
validation: [...]                                   # self-check results
```

Attribution method (same as metric_dictionary.yaml): additive metrics use the contribution share of the increment over the
8-week mean; ratio metrics use a shift-share decomposition into rate effect + mix effect. Every gold number is produced by
`build_cases.py` running DuckDB SQL on the snapshot CSVs; nothing is hand-written.

## Self-checks (gold/<split>/validation_report.md)

For each case the build checks automatically: the anomaly flag matches the expectation; the change is at least 1.5pp away from
the 5% threshold; the same headline on the clean base is **not** anomalous (the anomaly comes entirely from the injection); the
expected driver is the top contributor and explains >= 50%; mix cases have a mix effect >= 60%; the hypothesis verdict matches
the expectation; and every factual statement in the conclusion (e.g. "unit price is flat", "Google did not decline") has a
numeric assertion behind it. The build also asserts every anomaly type has at least 5 cases and every case has a split.

## What the agent may see

- Visible: `data/snapshots/<snapshot_id>/` (or the .duckdb built from it), the question from `gold/<split>/cases_public.jsonl`,
  `config/metric_dictionary.yaml`, `config/business_calendar.yaml`.
- Hidden: `config/cases_train.yaml`, `config/cases_test.yaml`, everything else under `gold/`, `data/base/`, and this README
  (it maps case-id ranges to anomaly types, so do not pass the case id to the agent either).

## Building and evaluating an agent

**Inputs per case:** the `question`, a read-only DuckDB built from the case's snapshot, `metric_dictionary.yaml` and
`business_calendar.yaml`. A minimal tool set is `run_sql(query)` (read-only connection, row limit, returns a markdown table),
`get_schema()` and optionally `read_config(name)` (or put both configs in the system prompt).

**Suggested analysis steps** (they mirror how the gold is computed):

1. Parse the question: metric, scope (site / country / department / channel), periods. Resolve aliases (Brazil = `Brasil`,
   Google = Search = Adwords).
2. Compute the headline metric for W37–W45: current week, previous week, 8-week mean.
3. Decide `anomaly_exists` with `|current / 8-week mean − 1| > 5%`; the WoW change is descriptive only.
4. Check the business calendar: WoW comparisons involving China or the whole site are affected by the W44 pre-sale.
5. Drill down by country, channel, category, browser and distribution center: contribution share for additive metrics,
   shift-share (rate effect + mix effect) for ratio metrics.
6. If the question contains a hypothesis, state supported / rejected with numbers.
7. Output a conclusion, detailed markdown tables, and a JSON block whose keys match the gold:

```json
{"anomaly_exists": true, "metric": "return_rate", "current_period_value": 0.181,
 "comparison_period_value": 0.112, "baseline_8p_mean": 0.110,
 "root_cause_type": "category_return_spike",
 "main_driver": {"dimension": "category", "value": "Jeans"},
 "hypothesis_check": {"verdict": "rejected"}}
```

`root_cause_type` should be one of the 11 types above (give the agent the list as an enum).

**Evaluation** (compare with `gold/<split>/gold_cases.jsonl`, report accuracy per anomaly type):

| field | rule |
|---|---|
| `anomaly_exists`, `root_cause_type`, `main_driver.dimension` / `value`, `hypothesis_check.verdict` | exact match |
| current / previous / 8-week mean | within `expected_values.tolerance` |
| conclusion + tables | LLM-as-judge against `expected_output` and `required_evidence` |

**Using train vs test:**

- Train gold (`gold/train/`, `config/cases_train.yaml`) may be read freely by the developer: error analysis, prompt and
  tool design, few-shot examples, fine-tuning data.
- The agent must never see the gold of the case it is solving. If train cases are used as few-shot examples, exclude them
  from train scoring (or use leave-one-out). Never feed `injections_hidden` or `root_cause_type` to the agent.
- Encode general methods in the prompt ("check the calendar before attributing a WoW change in China"), not case-specific
  answers ("return spikes are usually Jeans"); test cases use different drivers.
- Train scores are optimistic. Run the test split once, after the agent is frozen, and report that number.
- All snapshots share one base, so unaffected slices have identical numbers across snapshots. A fine-tuned model can
  memorise them; regenerate the base with another seed if this matters.

**Traps the dataset tests:** calendar effects (C51–C55 style: a large WoW drop that is only last week's pre-sale), Simpson's
paradox (mix_shift), small-sample noise in small countries / channels, misleading hypotheses in the question, and changes
within ±5% that must be reported as no anomaly.

## Adding a case

Append an entry to `config/cases_train.yaml` or `config/cases_test.yaml` (with the matching `split`; case ids must be unique across both). Injection operators (`scripts/synth.py`):

| op | effect |
|---|---|
| `traffic_change` | scales all sessions of a slice (purchase sessions and their orders included); conversion unchanged |
| `nonpurchase_session_change` | scales only non-purchase sessions → conversion changes, orders unchanged |
| `conversion_change` | a share of purchase sessions fail at checkout (order removed, session ends with a cancel event) |
| `return_rate_target` / `cancel_rate_target` | pushes a slice's return / cancellation rate to a target (whole-order status change) |
| `basket_size_change` | multi-item orders shrink to one item (unit price kept flat) |
| `price_change` | multiplies a slice's selling price |
| `shipping_delay` | shifts a slice's shipped / delivered / returned times later |

Slice filters: `country / traffic_source / browser / category / department / distribution_center_id`.
Run `py scripts/build_cases.py` and check that both `gold/train/validation_report.md` and `gold/test/validation_report.md` are all green.

Hypothesis types: `member_change` (a member moved > 5% vs its mean), `series_change` (a series moved > 5%), `member_is_driver`
(the member is the top contributor and explains >= 50%), `any_member_rate_change` (any member's own rate moved > 5%).

## Known limitations

- Returns are whole-order returns (as in thelook: an order and its items share one status), so weekly return rates of a single
  country or category are noisy; use contribution shares for attribution.
- Every session has a logged-in user (raw thelook has anonymous sessions) so traffic and conversion can be split by country.
- Snapshots are "mature": all shipping / delivery / return outcomes are observed, so `returned_at` etc. may be later than the snapshot date.
- `users.traffic_source` (Search/Organic/Facebook/Email/Display) and the session source `events.traffic_source`
  (Adwords/Organic/Facebook/Email/YouTube) map one to one; Google = Search = Adwords.
- `reference/geo.csv` cleans a few dirty values (e.g. empty city names, truncated Polish postal codes).

## Final held-out evaluation

The final experiment used frozen commit `7f30efe2fc2b7407f7869e04438a5dc1fd1c4cdd`:
fixed SQL, single agent and Investigator + Verifier each ran the same 17 held-out cases once (51 runs).
All saved [traces and outcomes](runs/final_holdout_20261130/README.md), including unsuccessful cases, are retained.

The [current report](reports/final_evaluation/evaluation_report.md) separates diagnostic content from delivery.
Component scoring was added **after reviewing the initial results**, using the same saved outputs and including
unpublished drafts. It does not replace the [original implementation-level acceptance results](reports/final_evaluation_legacy_end_to_end/evaluation_report.md).
The proposal listed separate measures; it did not specify the strict nine-field joint acceptance criterion.
No model-assisted narrative judge or additional guardrail experiment was run for this final evaluation.

Reproduce or verify these reports without model calls, an API key, `.env`, DuckDB or restored snapshots:

```bash
python scripts/score_saved_outputs.py --check  # verify the committed metrics without writing files
python scripts/score_saved_outputs.py          # rebuild reports from the saved runs and gold
```

The offline script needs Python 3.10+ and PyYAML (the existing requirement is `PyYAML==6.0.3`).
Paths are resolved relative to this repository, so the script also works when invoked from another directory.
