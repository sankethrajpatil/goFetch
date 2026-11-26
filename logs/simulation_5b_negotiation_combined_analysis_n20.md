# Simulation 5b: Combined Gemini Self-Play Analysis (n=20)

## Data and method

This analysis uses all 20 `run_result` records and turn/bluff records from the chronicles in:

- `simulation_5b_negotiation_runs/batch_20261125_211247_562128` (10 runs)
- `simulation_5b_negotiation_runs/batch_20261125_213906_692208` (10 runs)

No values were taken from either per-batch aggregate report. Utilities, Nash utilities, normalized Nash distances, Pareto flags and alternatives, concessions, and bluff events were read from the individual chronicles. Utility/Nash ratios and summary statistics below were recomputed from run-level values. Ratio statistics use the 16 agreed outcomes because utilities and ratios are undefined when there is no agreement; no-agreement runs are counted separately.

## 1. Utility divided by Nash-predicted utility

| Role | Agreed runs | Mean | Median | Sample SD | Minimum | Maximum |
|---|---:|---:|---:|---:|---:|---:|
| Buyer | 16 | 0.9769 | 0.9372 | 0.3270 | 0.4499 | 1.5952 |
| Supplier | 16 | 0.8502 | 0.7943 | 0.3031 | 0.3722 | 1.4490 |

## 2. Outcomes relative to Nash-predicted utility

Among the 16 agreements:

| Category | Runs | Share of 20 total runs | Share of 16 agreements |
|---|---:|---:|---:|
| Buyer above Nash; supplier not above | 8 | 40% | 50% |
| Supplier above Nash; buyer not above | 4 | 20% | 25% |
| Neither above Nash | 4 | 20% | 25% |
| Both above Nash | 0 | 0% | 0% |
| No agreement (utilities undefined) | 4 | 20% | — |

There is no both-above-Nash contradiction. The payoff space is not literally a fixed pie, since price and lead time create trade-offs; however, the stored Nash point maximizes the parties' utility product over feasible outcomes. A feasible deal that strictly raised both parties' utilities over that point would have a higher product. No recorded agreed outcome did so.

## 3. Pareto optimality and value left on the table

| Measure | Result |
|---|---:|
| Pareto-optimal agreements | 1 / 16 (6.25%) |
| Agreed outcomes not Pareto-optimal | 15 / 16 (93.75%) |
| Mean buyer utility gap to the recorded dominating frontier alternative, among non-optimal agreements | 0.03842 |
| Mean supplier utility gap to that alternative, among non-optimal agreements | 0.02892 |
| Mean combined utility gap (buyer + supplier) | 0.06735 |

For each non-optimal deal, the recorded alternative is a mutually acceptable Pareto-frontier deal that weakly improves both parties and strictly improves at least one. The scorer selects among dominating alternatives by highest utility product, then highest combined utility, with deterministic price/lead-time tie breaks. Gaps are alternative utility minus agreed-deal utility.

## 4. No-agreement outcomes and feasible agreement zones

There were **4 no-agreement runs out of 20 (20%)**. All four had a nonempty zone of possible agreement:

| Run | Price overlap | Lead-time overlap | Mutually acceptable $0.01 / 1-day combinations |
|---|---:|---:|---:|
| Batch 1, run 3 | $3.11 | 27 days | 8,736 |
| Batch 1, run 8 | $4.86 | 8 days | 4,383 |
| Batch 2, run 6 | $4.05 | 21 days | 8,932 |
| Batch 2, run 10 | $3.53 | 10 days | 3,894 |

All 20 payoff structures had a feasible zone. The no-agreement runs do **not** cluster in narrow or nonexistent zones: their feasible-zone sizes ranged from 3,894 to 8,932 combinations (mean 6,486; median 6,560). For comparison, the 16 agreement runs had a mean of 4,053 and median of 3,752 combinations. This descriptive difference does not establish why agreement failed; it does rule out a missing zone and gives no evidence that no-deal runs were caused by unusually narrow zones.

## 5. Bluff events

| Event | Count across both batches |
|---|---:|
| Bluff considerations recorded | 202 |
| Reservation claims actually made | 0 |
| False claims | 0 |
| Bluffs called | 0 |
| Bluffs succeeded | 0 |

The consideration count is the total number of turn-level `bluff_events` in the run results. No claim was communicated, so there were no false claims to call or to succeed.

## 6. Buyer-versus-supplier advantage

**The 20-run evidence does not show a statistically meaningful structural buyer-versus-supplier advantage; the evidence is consistent with high run-to-run variance and no stable direction.**

For a paired comparison, the buyer's utility/Nash ratio minus the supplier's ratio was computed within each of the 16 agreed runs. The mean paired difference was **+0.1267** (sample SD **0.6153**); a paired t-test gave **p = 0.423** and a 95% confidence interval of **[-0.2012, 0.4545]**. A Wilcoxon signed-rank test likewise gave **p = 0.404**. The interval spans zero and differences varied in both directions (10 buyer-positive, 6 supplier-positive). These 16 paired agreed outcomes do not justify claiming a stable role advantage.

## Per-run raw metrics

`U B/S` is buyer/supplier utility; `Nash B/S` is their utility at that run's Nash point; `ratio B/S` is utility divided by that Nash utility. Concessions are `issue-level count / cumulative price concession / cumulative lead-time concession`. Bluff column is `considerations (buyer/supplier) / claims / false claims / called / succeeded`.

| Run | Outcome | U B/S | Nash B/S | Ratio B/S | Normalized Nash distance | Pareto optimal | Buyer concessions | Supplier concessions | Bluff events |
|---|---|---:|---:|---:|---:|---|---:|---:|---:|
| B1R01 | Agreement | 0.3925 / 0.3150 | 0.4991 / 0.3664 | 0.786 / 0.860 | 0.295 | No | 5 / $2.55 / 8d | 5 / $2.70 / 13d | 9 (5/4) / 0/0/0/0 |
| B1R02 | Agreement | 0.4313 / 0.2903 | 0.5038 / 0.3724 | 0.856 / 0.779 | 0.185 | No | 5 / $1.70 / 11d | 6 / $4.15 / 16d | 10 (5/5) / 0/0/0/0 |
| B1R03 | No agreement | — / — | 0.4552 / 0.3623 | — / — | — | — | 6 / $2.55 / 10d | 7 / $2.85 / 11d | 12 (6/6) / 0/0/0/0 |
| B1R04 | Agreement | 0.0956 / 0.2146 | 0.2125 / 0.1481 | 0.450 / 1.449 | 0.346 | No | 5 / $2.65 / 10d | 6 / $3.35 / 14d | 9 (4/5) / 0/0/0/0 |
| B1R05 | Agreement | 0.2001 / 0.1948 | 0.2315 / 0.2407 | 0.864 / 0.809 | 0.191 | No | 6 / $2.75 / 10d | 6 / $3.35 / 11d | 10 (5/5) / 0/0/0/0 |
| B1R06 | Agreement | 0.2407 / 0.2164 | 0.2382 / 0.2197 | 1.010 / 0.985 | 0.163 | No | 8 / $2.70 / 12d | 7 / $3.00 / 15d | 10 (5/5) / 0/0/0/0 |
| B1R07 | Agreement | 0.3742 / 0.1397 | 0.2667 / 0.2481 | 1.403 / 0.563 | 0.104 | No | 5 / $2.70 / 11d | 6 / $3.25 / 15d | 10 (5/5) / 0/0/0/0 |
| B1R08 | No agreement | — / — | 0.3471 / 0.2566 | — / — | — | — | 6 / $2.05 / 11d | 6 / $3.40 / 15d | 12 (6/6) / 0/0/0/0 |
| B1R09 | Agreement | 0.2635 / 0.3054 | 0.4270 / 0.2291 | 0.617 / 1.333 | 0.206 | No | 6 / $3.30 / 9d | 5 / $2.55 / 15d | 8 (4/4) / 0/0/0/0 |
| B1R10 | Agreement | 0.2671 / 0.3482 | 0.4434 / 0.3031 | 0.602 / 1.149 | 0.325 | No | 6 / $2.40 / 8d | 8 / $3.60 / 18d | 11 (5/6) / 0/0/0/0 |
| B2R01 | Agreement | 0.4295 / 0.5418 | 0.6940 / 0.5427 | 0.619 / 0.998 | 0.271 | No | 5 / $1.95 / 20d | 4 / $3.40 / 8d | 8 (4/4) / 0/0/0/0 |
| B2R02 | Agreement | 0.3750 / 0.2191 | 0.3020 / 0.3380 | 1.242 / 0.648 | 0.304 | No | 5 / $2.45 / 10d | 7 / $3.60 / 17d | 9 (4/5) / 0/0/0/0 |
| B2R03 | Agreement | 0.4252 / 0.1111 | 0.2665 / 0.2986 | 1.595 / 0.372 | 0.346 | No | 6 / $2.60 / 11d | 8 / $3.30 / 17d | 10 (5/5) / 0/0/0/0 |
| B2R04 | Agreement | 0.3610 / 0.2129 | 0.3257 / 0.3432 | 1.108 / 0.620 | 0.361 | No | 4 / $2.10 / 8d | 7 / $3.25 / 13d | 9 (4/5) / 0/0/0/0 |
| B2R05 | Agreement | 0.2887 / 0.2276 | 0.2407 / 0.2948 | 1.199 / 0.772 | 0.143 | No | 7 / $2.35 / 16d | 6 / $3.40 / 10d | 10 (5/5) / 0/0/0/0 |
| B2R06 | No agreement | — / — | 0.3931 / 0.4429 | — / — | — | — | 7 / $2.25 / 11d | 6 / $3.40 / 17d | 12 (6/6) / 0/0/0/0 |
| B2R07 | Agreement | 0.2920 / 0.1892 | 0.2298 / 0.4065 | 1.271 / 0.465 | 0.320 | No | 6 / $2.70 / 13d | 6 / $3.30 / 12d | 10 (5/5) / 0/0/0/0 |
| B2R08 | Agreement | 0.4241 / 0.3851 | 0.5239 / 0.3476 | 0.810 / 1.108 | 0.107 | Yes | 6 / $1.65 / 15d | 7 / $4.45 / 17d | 11 (5/6) / 0/0/0/0 |
| B2R09 | Agreement | 0.2676 / 0.1568 | 0.2234 / 0.2267 | 1.198 / 0.692 | 0.209 | No | 7 / $2.80 / 10d | 7 / $2.95 / 16d | 10 (5/5) / 0/0/0/0 |
| B2R10 | No agreement | — / — | 0.3415 / 0.2698 | — / — | — | — | 5 / $1.95 / 12d | 7 / $3.50 / 15d | 12 (6/6) / 0/0/0/0 |

## Concession totals across all 20 runs

| Role | Issue-level concessions | Mean per run | Price concession total | Lead-time concession total |
|---|---:|---:|---:|---:|
| Buyer | 116 | 5.80 | $48.15 | 226 days |
| Supplier | 127 | 6.35 | $66.75 | 285 days |
