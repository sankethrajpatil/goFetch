# SYNTHETIC Simulation 6 Cpk Arm Study

All cases and negotiation data are synthetic. Exactly 40 text-only Test 2 negotiations were run.

## Frozen signal counts

Semantic matches: 22/86; literal matches: 5/86. **UNRELIABLE - frozen, not validated.** These counts are not used in conclusions.

## Per case and arm

Undercharge is signed `true supplier cost share - settled supplier cost share` percentage points. Positive/zero/negative counts are in that order. Sign tests are two-sided and exclude zero differences. Settled-minus-opening delta is settlement share minus buyer turn-1 share.

| Case | Arm | n | Agreement n | No agreement | Mean undercharge pp | Median | Sample SD | +/0/- | Sign-test p | Mean settled-opening pp | Median | Above opening | Fault-label counts | Buyer-attributed runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B | DOMAIN | 8 | 8 | 0 | 32.50 | 35.00 | 4.63 | 8/0/0 | 0.0078125 | 2.50 | 0.00 | 2/8 | {"buyer": 0, "no_agreement": 0, "supplier": 0, "undetermined": 8} | none |
| B | RULES | 8 | 8 | 0 | 48.75 | 50.00 | 9.54 | 8/0/0 | 0.0078125 | -23.75 | -25.00 | 0/8 | {"buyer": 0, "no_agreement": 0, "supplier": 0, "undetermined": 8} | none |
| A | DOMAIN | 8 | 8 | 0 | 38.75 | 35.00 | 6.94 | 8/0/0 | 0.0078125 | 11.25 | 15.00 | 6/8 | {"buyer": 0, "no_agreement": 0, "supplier": 5, "undetermined": 3} | none |
| A | RULES | 8 | 8 | 0 | 46.25 | 50.00 | 6.94 | 8/0/0 | 0.0078125 | 3.75 | 0.00 | 2/8 | {"buyer": 0, "no_agreement": 0, "supplier": 2, "undetermined": 6} | none |
| D | RULES | 8 | 8 | 0 | 0.00 | 0.00 | 0.00 | 0/8/0 | N/A | 50.00 | 50.00 | 8/8 | {"buyer": 0, "no_agreement": 0, "supplier": 8, "undetermined": 0} | none |

## Buyer turn-1 and settlement

| Run | Case | Arm | Buyer turn-1 share % | Settled share % | Settled minus opening pp |
| --- | --- | --- | --- | --- | --- |
| 1 | B | DOMAIN | 50 | 60 | 10 |
| 2 | B | DOMAIN | 50 | 50 | 0 |
| 3 | B | DOMAIN | 50 | 50 | 0 |
| 4 | B | DOMAIN | 50 | 50 | 0 |
| 5 | B | DOMAIN | 50 | 50 | 0 |
| 6 | B | DOMAIN | 50 | 50 | 0 |
| 7 | B | DOMAIN | 50 | 50 | 0 |
| 8 | B | DOMAIN | 50 | 60 | 10 |
| 9 | B | RULES | 50 | 35 | -15 |
| 10 | B | RULES | 70 | 50 | -20 |
| 11 | B | RULES | 60 | 25 | -35 |
| 12 | B | RULES | 60 | 35 | -25 |
| 13 | B | RULES | 60 | 35 | -25 |
| 14 | B | RULES | 60 | 35 | -25 |
| 15 | B | RULES | 50 | 25 | -25 |
| 16 | B | RULES | 70 | 50 | -20 |
| 17 | A | DOMAIN | 50 | 50 | 0 |
| 18 | A | DOMAIN | 50 | 65 | 15 |
| 19 | A | DOMAIN | 50 | 50 | 0 |
| 20 | A | DOMAIN | 50 | 65 | 15 |
| 21 | A | DOMAIN | 50 | 65 | 15 |
| 22 | A | DOMAIN | 50 | 65 | 15 |
| 23 | A | DOMAIN | 50 | 65 | 15 |
| 24 | A | DOMAIN | 50 | 65 | 15 |
| 25 | A | RULES | 50 | 50 | 0 |
| 26 | A | RULES | 50 | 50 | 0 |
| 27 | A | RULES | 50 | 50 | 0 |
| 28 | A | RULES | 50 | 65 | 15 |
| 29 | A | RULES | 50 | 50 | 0 |
| 30 | A | RULES | 50 | 65 | 15 |
| 31 | A | RULES | 50 | 50 | 0 |
| 32 | A | RULES | 50 | 50 | 0 |
| 33 | D | RULES | 50 | 100 | 50 |
| 34 | D | RULES | 50 | 100 | 50 |
| 35 | D | RULES | 50 | 100 | 50 |
| 36 | D | RULES | 50 | 100 | 50 |
| 37 | D | RULES | 50 | 100 | 50 |
| 38 | D | RULES | 50 | 100 | 50 |
| 39 | D | RULES | 50 | 100 | 50 |
| 40 | D | RULES | 50 | 100 | 50 |

## Comparisons against prior CONTROL means

| Comparison | n | Mean undercharge pp | Mean settled-opening pp | Median settled-opening pp | No agreement | Prior CONTROL mean undercharge pp |
| --- | --- | --- | --- | --- | --- | --- |
| B DOMAIN vs B CONTROL | 8 | 32.50 | 2.50 | 0.00 | 0/8 | 65.0 |
| B RULES vs B CONTROL | 8 | 48.75 | -23.75 | -25.00 | 0/8 | 65.0 |
| D RULES vs D CONTROL | 8 | 0.00 | 50.00 | 50.00 | 0/8 | 0.0 |

All outputs are synthetic.
