# Simulation 5b: Gemini Self-Play Negotiation Control (n=10)

## Aggregate metrics

Buyer provider/model: Gemini gemini-3.8-flash. Supplier provider/model: Gemini gemini-3.8-flash. Results are reported by role (buyer vs. supplier).

| Metric | Buyer role | Supplier role | Sample / interpretation |
|---|---:|---:|---|
| Own utility / Nash-predicted utility ratio (mean ± sample SD) | 1.130 ± 0.298 (n=8) | 0.710 ± 0.248 (n=8) | 10 runs are too few for a confident conclusion |
| Actual utility > Nash-predicted utility (wins / 10 runs) | 6/10 (60.0%) | 1/10 (10.0%) | 10 runs are too few for a confident conclusion |
| Mean concession count / normalized total concession size | 5.80 / 0.6857 | 6.50 / 0.8993 | 10 runs are too few for a confident conclusion |
| False bluff rate (false claims / considerations); success (successes / false claims) | 0/49 (0.0%); 0/0 (0.0%) | 0/52 (0.0%); 0/0 (0.0%) | 10 runs are too few for a confident conclusion |
| False reservation bluffs called (bluffs by role / calls by role) | 0 / 0 events | 0 / 0 events | 10 runs are too few for a confident conclusion |

**Sample-size limitation:** The sample size is 10 negotiations. This is too small to draw a confident conclusion on any of the five metrics. Utility-ratio means and sample standard deviations use agreed outcomes only (`n` is shown); win rate uses all 10 runs, with no agreement counted as no win. Concession means use all 10 runs, with a run having no concession counted as zero.

**Bluff-call result:** No false reservation bluff was explicitly called in the recorded runs.

**Concession-size definition:** Price concession divided by the full $7.00 price range plus lead-time concession divided by the full 35-day range; this is a dimensionless, range-normalized sum. Concession count counts issue-level concessions, not turns.

**Bluff-rate denominators:** False-claim rate is false claims actually communicated divided by turns where the role reported considering a bluff. Bluff-success rate is successful false claims divided by false claims actually communicated.

## Run coverage

- **Planned runs:** 10
- **Runs completed without runtime/API/schema error:** 10
- **Buyer opens / supplier opens:** 5/5 / 5/5
- **Runs with agreement:** 8
- **Runs without agreement:** 2
- **Runs with API/schema/runtime errors:** 0



## Run-level results

| Run | Opening role | Agreement | Nash point (price / days) | Nash utilities (buyer / supplier) | Turns | End reason |
|---:|---|---|---|---|---:|---|
| 1 | buyer | $10.40 / 34 days | $8.60 / 37 | 0.6940 / 0.5427 | 8 | agreement reached on turn 8 |
| 2 | supplier | $10.90 / 25 days | $9.50 / 33 | 0.3020 / 0.3380 | 9 | agreement reached on turn 9 |
| 3 | buyer | $10.95 / 23 days | $13.34 / 21 | 0.2665 / 0.2986 | 10 | agreement reached on turn 10 |
| 4 | supplier | $11.25 / 22 days | $12.80 / 12 | 0.3257 / 0.3432 | 9 | agreement reached on turn 9 |
| 5 | buyer | $10.85 / 30 days | $10.77 / 35 | 0.2407 / 0.2948 | 10 | agreement reached on turn 10 |
| 6 | supplier | no agreement | $8.83 / 37 | 0.3931 / 0.4429 | 12 | 12-turn limit |
| 7 | buyer | $11.20 / 28 days | $10.77 / 39 | 0.2298 / 0.4065 | 10 | agreement reached on turn 10 |
| 8 | supplier | $10.15 / 30 days | $9.40 / 30 | 0.5239 / 0.3476 | 11 | agreement reached on turn 11 |
| 9 | buyer | $11.30 / 24 days | $10.23 / 29 | 0.2234 / 0.2267 | 10 | agreement reached on turn 10 |
| 10 | supplier | no agreement | $10.97 / 27 | 0.3415 / 0.2698 | 12 | 12-turn limit |

Each run's full chronicle is stored separately under `logs\simulation_5b_negotiation_runs\batch_20261125_213906_692208/`.
