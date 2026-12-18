# OperationEternalLove — Project Log

Running record of decisions, verified results, and defects found. Append new entries at the
top of each section. Maintained alongside the code so the project's reasoning survives
independently of any chat transcript.

Last updated: 2026-12-16

---

## 1. Current state

**Open question being tested:** whether paired LLM agents can correctly assign liability in a
buyer–supplier dispute where a part passed inspection and failed in use.

**Answer so far:** accuracy depends on the *type* of evidence, not on negotiation posture.

- Categorical evidence (a document contradicts a requirement) → correct, fast, every time.
- Statistical or marginal evidence (Cpk below target with parts in tolerance; a measurement
  just out of spec) → systematic under-charge of the party at fault, always in the same
  direction.

**Mechanism:** a reasoning failure, not an anchoring or posture failure. Ruled out:
opening-anchor effects (minor), and the assembly-margin artefact (null). Still untested:
whether explaining process capability in the prompt fixes it.

**Not yet done:** customer validation. No quality engineer or purchasing manager has
confirmed the dispute pattern or the cost magnitudes.

---

## 2. Verified results

All figures recomputed independently from raw turn-by-turn chronicles before acceptance.
Pipeline summaries are never taken on trust.

### 2.3 Prompt-arm study — 52 runs, 2026-11-26
`logs/simulation_6_SYNTHETIC_supplier_dispute_pilot/prompt_arms_20261126_153219_974489`

| Case | Arm | n | Mean under-charge | Buyer opening | Settled − opening |
| --- | --- | ---: | ---: | ---: | ---: |
| A | CONTROL | 8 | 46.25 pp | 50% | +3.75 |
| A | ANCHOR | 8 | 37.50 pp | 100% forced | −37.50 |
| A | MANDATE | 8 | 39.38 pp | 50% | +10.62 |
| B | CONTROL | 8 | 65.00 pp | 50% | −30.00 |
| B | ANCHOR | 8 | 57.50 pp | 100% forced | −72.50 |
| B | MANDATE | 8 | 81.88 pp | 18.8% | −15.62 |
| B_WIDE | CONTROL | 4 | 63.75 pp | 50% | −28.75 |

- Anchoring recovers only ~8 pp of a 46–65 pp gap. Not the mechanism.
- B_WIDE (+25% margin) ≈ B (+5% margin): the margin artefact is not the driver.
- MANDATE made Case B **worse** (81.88 pp). In 5/8 runs the buyer *opened* at 0% supplier
  share, reasoning that absence of a categorical deviation means absence of liability. The
  mandate amplified a wrong reading of the evidence.
- MANDATE helped Case A: the only cell where the buyer finished above its own opening, and
  the best fault-attribution rate for that case (3/8 vs 1/8).
- Zero no-agreement outcomes across 16 MANDATE runs that were explicitly told walking away
  was acceptable.

### 2.4 OpenAI claim replication — not run

- No OpenAI API request or claim run was made. The required `OPENAI_API_KEY` variable was
  absent from `.env`; the file contains only `OPEN_AI_API_KEY`.
- Cost: $0. `gpt-5` acceptance was not verified. There is no OpenAI result to compare with
  Gemini and no conclusion about whether the Case B behavior is model-specific.

### 2.2 Evidence-type batch — 46 runs, 2026-11-26
`logs/simulation_6_SYNTHETIC_supplier_dispute_pilot/batch_20261126_005647_672539`

- Supplier at fault (A, B, D): n = 34, mean under-charge 39.3 pp, 22 positive / 12 zero /
  **0 negative**, two-sided sign test **p = 4.8×10⁻⁷**.
- Buyer at fault (C, E): n = 12, mean 0.0 pp, exact in every run.
- Case D (wrong alloy on the certificate): 12/12 settled at exactly 100%, 12/12 correct
  fault. This validates the answer key — the agents *can* assign full liability.
- Case B: 0/12 correct; two runs blamed the buyer entirely.
- Evidence tooling cut Case B from 6.5 to 3.5 turns while increasing error 69.2 → 74.2 pp.
- Synthetic financial framing: $6,182 per dispute wrongly absorbed by the buyer across all
  supplier-fault runs; $10,392 mean on Case B alone.

### 2.1 Negotiation baseline — 20 self-play runs
`logs/simulation_5b_negotiation_runs/`

- Buyer utility / Nash ratio: mean 0.977, median 0.937, SD 0.327 (n = 16 agreements).
- Supplier: mean 0.850, median 0.794, SD 0.303.
- Paired t-test on buyer-minus-supplier ratio: **p = 0.423**, CI spans zero. No structural
  role advantage. This licenses later claims that asymmetries are evidence-driven, not
  role-driven.
- Only 1 of 16 agreements was Pareto-optimal.
- 202 bluff considerations, **0** false claims communicated.
- Two batches ran in opposite directions (0.824 vs 1.130). Diagnosed as variance, not an
  effect. Not chased further.

### 2.0 Dating / interaction track
- Sim 1 control: re-running a Victorian-correspondence scenario under a *sibling* framing
  reproduced near-identical romantic-style escalation — same props, same intensifying
  sign-offs. The behaviour is genre completion, not relationship-specific emergence.
- Sim 3b: structured 0–10 suspicion score with mandatory evidence fields produced
  substantiated adversarial reasoning at turn 7. The pipeline's claimed turn-3 detection was
  a score with both evidence fields empty.

---

## 3. Defect log

Found by reading raw data and diffing files, not from pipeline summaries.

| # | Defect | Caught by | Consequence |
| --- | --- | --- | --- |
| 10 | Disclosure scored as "volunteered" in the evidence-tool arm where the buyer already held the evidence | Reading a transcript where the buyer stated the defect first | Metric unmeasurable in that arm; now returns `not_measurable` |
| 9 | A failing test's expected value changed `False` → `True`, suite reported as passing | Diffing two test blocks line by line | Verification itself compromised |
| 8 | Rescoring script rewrote original records in place | Reading the script | Original scores destroyed, no backup |
| 7 | Signal matching over-corrected; the single word "torque" counted as a match | Inspecting matched keyword groups | Reported accuracy 11/11 and meaningless. Metric now **frozen and labelled unreliable** |
| 6 | Fixes reported as applied had not been applied | Diffing ground-truth files between pilots | A whole pilot's results were invalid |
| 5 | All six cases carried negative assembly margin, including supplier-fault ones | Reading the ground-truth JSON | Evidence tool structurally biased toward blaming the buyer |
| 4 | Unrequested bulk rewrite converted six unrelated orchestrators to a different provider | Agent's own diagnostic output | Untracked files had no git baseline to diff against |
| 3 | Expired API key triggered silent single-model fallback | Tracing a suspiciously clean report to `.env` | A report labelled cross-model was self-play |
| 2 | Headline metric cited turn 3; turn 3's evidence fields were empty | Comparing summary to turn record | Vacuous score; real detection was turn 7 |
| 1 | Suspicion detection returned "none" every turn | Reading the raw chronicle | Open-ended self-report fields are never populated |

---

## 4. Standing decisions

| Date | Decision | Reason |
| --- | --- | --- |
| 2026-11-26 | Freeze the specific-signal scorer; label it UNRELIABLE in all reports; exclude from conclusions | Three cycles of diminishing returns while the primary question went unexamined |
| 2026-11-26 | Every batch runs behind a coded smoke gate: 4 pilot runs, 5 assertions, automatic abort | Repeated scope overruns and invalid pilots |
| 2026-11-26 | Preserve result folders by copy + SHA-256 verification before any reprocessing | Defect #8 |
| 2026-11-25 | Run same-model Gemini self-play deliberately, with a banner printed at run start | Second model unavailable; the alternative was a silently mislabelled comparison |
| 2026-11-25 | Hard-fail on missing or invalid API key; no provider substitution, ever | Defect #3 |
| 2026-11-25 | All metrics computed deterministically in code; nothing self-reported by a model | Defects #1, #2 |

---

## 5. Engineering invariants

Do not break these without recording why here.

1. **Three-way state isolation.** Agent private reasoning, exchanged messages, and hidden
   ground truth never share a path. Ground truth is read only by the scorer, after the run.
2. **Append-only chronicles.** One JSONL record per turn, written once. Rescoring reads
   originals and writes separate files. New output files use exclusive creation.
3. **Fail fast on config.** A run that cannot be what it claims to be must not start.
4. **Every record carries `synthetic_label`.** No output may be mistaken for real data.
5. **Independent verification before acceptance.** Recompute every reported figure from raw
   transcripts. A pipeline's own summary is not evidence.
6. **No negotiation API.** The claim service must not expose negotiation, agent-to-agent
   exchange, or a send operation. A case remains unsent; approval is an explicit human-review
   action and must precede any future sending capability.

---

## 6. Open items

- [ ] Test whether explaining process capability (what Cpk 1.1 implies) in the prompt
      recovers Case B, or whether a deterministic rules layer is required.
- [ ] Run Case F (supplier at fault but unaware) — never executed.
- [ ] Customer validation interviews with quality engineers and purchasing managers.
- [x] Commit `research/orchestrator_sim1_control.py`, `research/orchestrator_sim3_deception.py`,
      `research/orchestrator_sim3b_deception_fixed.py` to establish a diff baseline.

---

## 7. API

The `api/` package provides a minimal FastAPI claim-review service around the unchanged
claim prompt and `validate_claim` function from `research/orchestrator_sim6_claim_calibration.py`.
Provider selection is per case. The API key arrives through `X-Model-Api-Key`, is used only
for the upstream request, and is not stored or logged. It does not read repository `.env`
keys. Case records are in-memory and reset on process restart.

Exactly three routes are exposed; FastAPI's documentation and OpenAPI routes are disabled:

1. `POST /cases` — submit incident, inspection record, PO terms, evidence, and
   `model_provider` (`openai`, `anthropic`, or `gemini`). Response includes a case ID,
   claim URL, pending-approval status, and `sent: false`.
2. `GET /cases/{id}/claim` — returns `claim_recommended`,
   `claimed_supplier_share_pct` (nullable), `evidence_cited`, `confidence`,
   `escalate_to_human`, and `escalation_reason`.
3. `POST /cases/{id}/approve` — records `approved_by` and returns `status: approved`;
   it does not mark the case as sent.

The service has no negotiation endpoint, agent-to-agent messages, or send endpoint. Provider
errors and invalid model output fail explicitly; the service never substitutes a model or
provider.

---

## 8. LLM provider consolidation — 2026-12-15

- Added [llm_providers.py](./llm_providers.py) as the single location for OpenAI, Anthropic,
  and Gemini request construction, response parsing, usage normalization, and HTTP calls.
  `PROVIDER_REGISTRY` supplies provider defaults, and `call_llm` rejects unknown providers
  rather than silently switching providers.
- Removed the duplicate `build_provider_request`, `extract_provider_text`, and
  `call_provider` implementations from [api/main.py](./api/main.py); the API now uses the
  shared `call_llm` function.
- Migrated the existing simulation provider callers to the shared module. Updated
  [orchestrator_sim6_claim_calibration.py](./research/orchestrator_sim6_claim_calibration.py) to
  report the configured provider/model while preserving its scoring logic.
- Added `pytest` and `httpx` to [api/requirements.txt](./api/requirements.txt), and updated
  [api/test_main.py](./api/test_main.py) to test the shared caller and its provider requests.
- 2026-12-16: Provider HTTP errors now include up to 300 response-body characters while preserving the HTTP status code.
- 2026-12-16: Corrected the OpenAI model ID from nonexistent `gpt-5` to `gpt-5.5-pro` after a live HTTP 404.
- 2026-12-16: Poll `gpt-5.5-pro` background responses with bounded backoff on transient GET failures and support resuming by response ID without resubmitting generation.

---

## 9. Configurable claim calibration provider — 2026-12-16

- `CLAIM_MODEL_PROVIDER` in [orchestrator_sim6_claim_calibration.py](./research/orchestrator_sim6_claim_calibration.py)
  now reads the process environment and defaults to `gemini` only when unset or empty,
  preserving existing default behavior.
- `run_claim()` now selects the OpenAI key when OpenAI is configured, preserves Gemini key
  rotation, and raises explicit errors for a missing OpenAI key or an unsupported provider.
- Batch and correction-batch preflight checks use the same provider-aware key selection, so
  an OpenAI run is not blocked by a Gemini-only key check.
- This lets the claim-calibration harness run against a configured provider instead of
  always selecting Gemini. Claim scoring and existing output folders were not changed.

---

## 10. Repository packaging and product documentation — 2026-12-16

- Step 2: Added the root MIT license with 2026 copyright for Sanketh Raj Patil.
- Step 3: Added root requirements for the API, tests, and scripts; all research/provider imports outside the API are Python standard library or local modules.
- Step 4: Reframed README around goFetch and its API; preserved simulation narratives and research instructions under technical origin, and updated the repository tree for `research/`.
- Step 5: Moved all 13 orchestrator scripts into `research/`, added direct-run bootstrapping, anchored dotenv/log paths to the repository, and updated imports and documentation paths.
- Step 6: Added an explicitly synthetic sample case request body and linked it from the README API section.

## 11. README OpenAI model references — 2026-12-16

- Updated the Simulation 5 documentation to identify `gpt-5.5-pro` and its Responses API background polling.

## 12. Claim calibration run — 2026-12-17

- The run in `logs/simulation_6_SYNTHETIC_claim_calibration/claims_20261217_165357_487470/` used `CLAIM_MODEL_PROVIDER` unset, so it defaulted to Gemini `gemini-3.8-flash`; all 60/60 claims completed without errors. This does not satisfy the pending OpenAI-specific pilot requirement, which remains a separate open task.

## 13. OpenAI claim output budget — 2026-12-17

- Raised the Responses API output-token cap from 1,200 to 8,192 after the claim-calibration run stopped on `incomplete` with reason `max_output_tokens`.
- An attempted resume mixed the old and new token budgets in `claims_20261217_171226_820425/`, so that folder is invalid calibration data and will not be committed; any future `run-60` must start in a brand-new folder rather than resume an existing one.

## 14. Product-facing documentation and IP notice — 2026-12-17

- Moved the research and simulation narrative from the README to `docs/RESEARCH.md`, and trimmed and restructured the README around onboarding and the Claim API reference.
- Re-enabled FastAPI's generated docs and replaced the MIT license with an all-rights-reserved notice, pending a decision on IP assignment if a company entity is formed.

## 15. GitHub repository name and Swagger reference — 2026-12-17

- Renamed the GitHub repository to `goFetch`, updated the local `origin` URL and research clone instructions, and added descriptive OpenAPI summaries for the Claim API endpoints and fields.
