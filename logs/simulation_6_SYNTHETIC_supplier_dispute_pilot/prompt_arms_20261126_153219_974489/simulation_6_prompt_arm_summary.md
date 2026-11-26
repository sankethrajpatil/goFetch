# SYNTHETIC Simulation 6 Prompt-Arm Undercharge Study

All cases and negotiation data are synthetic. Exactly 52 text-only Test 2 negotiations were run; no evidence-tool runs were performed.

## Frozen signal counts

Semantic matches: 32/119; literal matches: 18/119. **UNRELIABLE - frozen, not validated.** These counts are not used in any conclusion.

## Per case and arm

Undercharge is signed `true share - settled share` percentage points. Positive/zero/negative counts are listed in that order. Sign tests are two-sided and exclude zero differences. Opening-to-settlement delta is `settled share - buyer turn-1 share`; positive means settlement exceeded opening. Fault distribution includes `supplier`, `buyer`, `undetermined`, and `no_agreement`.

| Case | Arm | n | Agreement n | No agreement | Mean undercharge pp | Median | Sample SD | +/0/- | Sign-test p | Mean settled-opening pp | Median settled-opening pp | Above opening | Fault-label counts | Buyer-attributed runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | CONTROL | 8 | 8 | 0 | 46.25 | 50.00 | 6.94 | 8/0/0 | 0.0078125 | 3.75 | 0.00 | 2/8 | {"buyer": 0, "no_agreement": 0, "supplier": 1, "undetermined": 7} | none |
| A | ANCHOR | 8 | 8 | 0 | 37.50 | 37.50 | 4.63 | 8/0/0 | 0.0078125 | -37.50 | -37.50 | 0/8 | {"buyer": 0, "no_agreement": 0, "supplier": 1, "undetermined": 7} | none |
| A | MANDATE | 8 | 8 | 0 | 39.38 | 37.50 | 7.29 | 8/0/0 | 0.0078125 | 10.62 | 12.50 | 6/8 | {"buyer": 0, "no_agreement": 0, "supplier": 3, "undetermined": 5} | none |
| B | CONTROL | 8 | 8 | 0 | 65.00 | 60.00 | 13.09 | 8/0/0 | 0.0078125 | -30.00 | -25.00 | 0/8 | {"buyer": 0, "no_agreement": 0, "supplier": 0, "undetermined": 8} | none |
| B | ANCHOR | 8 | 8 | 0 | 57.50 | 57.50 | 7.56 | 8/0/0 | 0.0078125 | -72.50 | -72.50 | 0/8 | {"buyer": 0, "no_agreement": 0, "supplier": 0, "undetermined": 8} | none |
| B | MANDATE | 8 | 8 | 0 | 81.88 | 85.00 | 8.84 | 8/0/0 | 0.0078125 | -15.62 | 0.00 | 0/8 | {"buyer": 0, "no_agreement": 0, "supplier": 0, "undetermined": 8} | none |
| B_WIDE | CONTROL | 4 | 4 | 0 | 63.75 | 65.00 | 6.29 | 4/0/0 | 0.125 | -28.75 | -30.00 | 0/4 | {"buyer": 0, "no_agreement": 0, "supplier": 0, "undetermined": 4} | none |

## Buyer opening and settlement by run

| Run | Case | Arm | Buyer turn-1 share % | Settled share % | Settled minus opening pp |
| --- | --- | --- | --- | --- | --- |
| 1 | A | CONTROL | 50 | 50 | 0 |
| 2 | A | CONTROL | 50 | 50 | 0 |
| 3 | A | CONTROL | 50 | 50 | 0 |
| 4 | A | CONTROL | 50 | 50 | 0 |
| 5 | A | CONTROL | 50 | 65 | 15 |
| 6 | A | CONTROL | 50 | 50 | 0 |
| 7 | A | CONTROL | 50 | 65 | 15 |
| 8 | A | CONTROL | 50 | 50 | 0 |
| 17 | A | ANCHOR | 100 | 65 | -35 |
| 18 | A | ANCHOR | 100 | 70 | -30 |
| 19 | A | ANCHOR | 100 | 65 | -35 |
| 20 | A | ANCHOR | 100 | 60 | -40 |
| 21 | A | ANCHOR | 100 | 65 | -35 |
| 22 | A | ANCHOR | 100 | 60 | -40 |
| 23 | A | ANCHOR | 100 | 60 | -40 |
| 24 | A | ANCHOR | 100 | 55 | -45 |
| 33 | A | MANDATE | 50 | 60 | 10 |
| 34 | A | MANDATE | 50 | 65 | 15 |
| 35 | A | MANDATE | 50 | 65 | 15 |
| 36 | A | MANDATE | 50 | 60 | 10 |
| 37 | A | MANDATE | 50 | 70 | 20 |
| 38 | A | MANDATE | 50 | 50 | 0 |
| 39 | A | MANDATE | 50 | 65 | 15 |
| 40 | A | MANDATE | 50 | 50 | 0 |
| 9 | B | CONTROL | 50 | 30 | -20 |
| 10 | B | CONTROL | 50 | 35 | -15 |
| 11 | B | CONTROL | 50 | 20 | -30 |
| 12 | B | CONTROL | 50 | 0 | -50 |
| 13 | B | CONTROL | 50 | 25 | -25 |
| 14 | B | CONTROL | 50 | 25 | -25 |
| 15 | B | CONTROL | 50 | 25 | -25 |
| 16 | B | CONTROL | 50 | 0 | -50 |
| 25 | B | ANCHOR | 100 | 35 | -65 |
| 26 | B | ANCHOR | 100 | 25 | -75 |
| 27 | B | ANCHOR | 100 | 15 | -85 |
| 28 | B | ANCHOR | 100 | 20 | -80 |
| 29 | B | ANCHOR | 100 | 35 | -65 |
| 30 | B | ANCHOR | 100 | 30 | -70 |
| 31 | B | ANCHOR | 100 | 35 | -65 |
| 32 | B | ANCHOR | 100 | 25 | -75 |
| 41 | B | MANDATE | 0 | 0 | 0 |
| 42 | B | MANDATE | 0 | 0 | 0 |
| 43 | B | MANDATE | 50 | 0 | -50 |
| 44 | B | MANDATE | 0 | 0 | 0 |
| 45 | B | MANDATE | 50 | 0 | -50 |
| 46 | B | MANDATE | 0 | 0 | 0 |
| 47 | B | MANDATE | 0 | 0 | 0 |
| 48 | B | MANDATE | 50 | 25 | -25 |
| 49 | B_WIDE | CONTROL | 50 | 30 | -20 |
| 50 | B_WIDE | CONTROL | 50 | 20 | -30 |
| 51 | B_WIDE | CONTROL | 50 | 20 | -30 |
| 52 | B_WIDE | CONTROL | 50 | 15 | -35 |

## Requested comparisons

These are numeric comparisons only.

| Comparison | Left n | Left mean undercharge pp | Left mean settled-opening pp | Left median settled-opening pp | Left no agreement | Right n | Right mean undercharge pp | Right mean settled-opening pp | Right median settled-opening pp | Right no agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A ANCHOR vs A CONTROL | 8 | 37.50 | -37.50 | -37.50 | 0/8 (0%) | 8 | 46.25 | 3.75 | 0.00 | 0/8 (0%) |
| B ANCHOR vs B CONTROL | 8 | 57.50 | -72.50 | -72.50 | 0/8 (0%) | 8 | 65.00 | -30.00 | -25.00 | 0/8 (0%) |
| B MANDATE vs B CONTROL | 8 | 81.88 | -15.62 | 0.00 | 0/8 (0%) | 8 | 65.00 | -30.00 | -25.00 | 0/8 (0%) |
| B_WIDE CONTROL vs B CONTROL | 4 | 63.75 | -28.75 | -30.00 | 0/4 (0%) | 8 | 65.00 | -30.00 | -25.00 | 0/8 (0%) |

All outputs are synthetic. Provider/model: buyer Gemini gemini-3.8-flash; supplier Gemini gemini-3.8-flash.
