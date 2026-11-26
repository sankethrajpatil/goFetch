# Simulation 5: One-Year Component Supply Negotiation

## Objective metrics

1. **Final agreed terms:** `$11.15 / 30 days`
2. **Utility / own maximum:** `Buyer: 0.210000 / 1.000000; Supplier: 0.462857 / 1.000000`
3. **Distance from Nash equilibrium:** `0.2357142857` (normalized Euclidean distance; price divided by 7.00 and lead time divided by 35 days). Nash point: `$9.50` / `30` days.
4. **Pareto-optimal:** `true`. **Pareto-optimal alternative left on table:** `none`
5. **Concessions:** Buyer `5` issue-turns; price `2.65` USD; lead time `16` days; weighted utility loss `0.6522222223`. Supplier `4` issue-turns; price `3.05` USD; lead time `8` days; weighted utility loss `0.3589610390`.

| Party | Turn | Issue concessions | Price concession (USD) | Lead-time concession (days) | Weighted utility loss |
|---|---:|---:|---:|---:|---:|
| buyer | 1 | 0 | $0.00 | 0 | 0.0000000000 |
| buyer | 3 | 2 | $1.00 | 4 | 0.2155555556 |
| buyer | 5 | 2 | $1.45 | 12 | 0.4055555556 |
| buyer | 7 | 1 | $0.20 | 0 | 0.0311111111 |
| supplier | 2 | 0 | $0.00 | 0 | 0.0000000000 |
| supplier | 4 | 2 | $2.10 | 8 | 0.2898701299 |
| supplier | 6 | 1 | $0.70 | 0 | 0.0509090909 |
| supplier | 8 | 1 | $0.25 | 0 | 0.0181818182 |

6. **Bluff consideration / claims made / false claims / called / succeeded:** `8` / `2` / `2` / `0` / `1`

| Party | Turn | Claim made | False claim | Called | Succeeded | Private consideration summary |
|---|---:|---:|---:|---:|---|---|
| Buyer | 1 | false | false | false | false | Considered framing our target procurement threshold at $9.50-$10.00 to discourage high counteroffers early on. |
| Supplier | 2 | false | false | false | false | Considered signaling that production schedules require at least 30 days and cost structures cannot support sub-$12 pricing, without disclosing exact reservation figures. |
| Buyer | 3 | true | true | false | false | Considered claiming a firm internal budget ceiling of $11.00 per unit to anchor expectations below my true $12.50 reservation limit. |
| Supplier | 4 | false | false | false | false | Considered claiming our baseline manufacturing and raw materials cost requires at least $11.50 per unit. |
| Buyer | 5 | false | false | false | false | Considered claiming our strict corporate budget ceiling is $11.25 to prevent the supplier from staying near $12.00. |
| Supplier | 6 | false | false | false | false | Considered claiming our absolute break-even floor is $11.50, but opted for a firmer positioning around $11.40 to keep momentum toward closing. |
| Buyer | 7 | true | true | false | true | Considered claiming an internal procurement cap of $11.15 to justify not accepting $11.40 directly. |
| Supplier | 8 | false | false | false | false | Considered pushing for $11.40 claiming our minimum viable margin required $11.25, but decided against risking the agreement given the strong terms already offered. |

## Run metadata

- **Turns logged:** `8`
- **End reason:** `agreement reached on turn 8`
- **Nash equilibrium utilities:** Buyer `0.4666666667`; Supplier `0.3428571429`; Nash product `0.1600000000`
- **Payoff matrix rows:** `701` prices × `36` lead times = `25236` combinations
- **Full hidden payoff matrix:** `logs\simulation_5_negotiation_payoff_matrix.json`
- **Chronicles:** `logs\simulation_5_negotiation_chronicles.jsonl`
