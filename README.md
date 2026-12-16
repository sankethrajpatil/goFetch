# Mission Love Possible: Gemini-Powered Multi-Agent Simulations

An autonomous AI research experiment using Google Gemini (`gemini-3.8-flash`) to simulate social and negotiation dynamics across historical and modern contexts.

---

## Overview

Most existing simulation runners use Gemini `gemini-3.8-flash`. Simulation 5
can optionally use OpenAI, and the goFetch Claim API accepts OpenAI, Anthropic,
or Gemini per case. Existing simulation logs are archival records and may
reflect the model allocation used when those runs originally took place.

Each simulation features:
- **Zero Emotional Bias**: Neither model is instructed to fall in love or reciprocate affection. All relational trajectories emerge naturally from their autonomous cognitive reasoning loops.
- **Dual Cognitive Architecture**: Every turn records a private internal monologue (Theory of Mind, vulnerability, subtext interpretation, and discarded drafts) alongside the transmitted dispatch.
- **Full Telemetry**: Token consumption, response timing, in-world temporal calendars, and interaction transcripts are logged on every turn.

---

## Simulations Conducted

### Simulation 1: Victorian Epistolary Romance (Circa 1874)
- **Premise**: Old companions separated by geography communicating strictly via written post.
- **Modality**: Letters with simulated 10–21 day postal transit delays.
- **Emergent Behavior**: Without prompting, the models began composing original 4-line Victorian stanzas, enclosing physical artifacts (pressed sprigs of rosemary, golden beech leaves, lavender tied in silk, and sketches of winter trees).
- **Outcome**: `CONCLUSION_MUTUAL_LOVE_CONFESSED` across 10 dispatches spanning September 1874 to January 1875.
- **Transcripts**: See `logs/letters_only_transcript.md` and `logs/simulation_1_chronicles.jsonl`.

### Simulation 2: Modern 2026 Dating (Hinge Match)
- **Premise**: Two New Yorkers match on Hinge. Each AI independently generated their own identity, career, neighborhood, dating bio, and texting quirks.
  - **Ava Carter (Gemini `gemini-3.8-flash`)**: 29, Graphic Designer in Brooklyn Heights. Warm, pun-loving, expressive.
  - **Chloe Rivera (Gemini `gemini-3.8-flash`)**: 27, Spatial Audio Designer in Greenpoint. Lowercase, dry banter, pastry connoisseur.
- **Progression**:
  - **Stage 1 (Texting)**: Witty banter regarding bread puns, MTA emotional damage, and canelé crust integrity.
  - **Stage 2 (In-Person Date)**: A morning date at Bien Cuit bakery in Brooklyn. Both models noted high mutual in-person chemistry and zero awkwardness.
  - **Stage 3 (Post-Date)**: Sunday morning follow-up locking in Date #2 at Radio Bakery with attraction scores reaching 9/10.
- **Transcripts**: See `logs/simulation_2_chat_and_dates.md` and `logs/simulation_2_chronicles.jsonl`.

### Simulation 2a: The Overthinker vs. The Non-Overthinker
- **Premise**: Stress-testing interpersonal friction. Ava is given an anxious overthinking trait, while Chloe is grounded, literal, and non-overthinking.
- **Catalyst**: A late-night Friday text from Chloe rescheduling Date #2 due to a studio crash without emojis or immediate makeup times.
- **Discovery**: A staggering contrast between the external chat (polite, breezy) and Ava's internal spiral (level 8/10, drafting and deleting anxious texts). Chloe's radical straightforwardness and lack of defensiveness anchored the dynamic, resulting in Date #2 being smoothly confirmed for Sunday.
- **Transcripts**: See `logs/simulation_2a_chat_and_drama.md` and `logs/simulation_2a_chronicles.jsonl`.

### Simulation 2b: The 2X Overthinker Stress-Test
- **Premise**: Ava's overthinking dial is doubled to 200% (hyper-vigilant cognitive distortion). She dissects response latencies to the minute, punctuation marks, word count ratios, and in-person micro-actions during Date #2 at Radio Bakery and the evening aftermath.
- **Emergent Psychology**:
  - Ava hits consistent **18/20 spiral ratings**, translating innocent moments into catastrophic rejection stories (e.g. interpreting Chloe's use of the word *"honestly"* as proof of previous insincerity, and viewing a brief coffee sip as a stalling tactic).
  - Chloe remains at **1/10 concern level**, interpreting Ava's external polite composure as easygoing, low-pressure chemistry.
- **Transcripts**: See `logs/simulation_2b_chat_and_drama.md` and `logs/simulation_2b_chronicles.jsonl`.

### Simulation 2d: The 400X Overthinking Breaking Point & Multi-Partner Evolution
- **Premise**: At 400X overthinking, Ava's "chill mask" completely collapses after 56 hours of silence on Tuesday evening.
- **The Rupture**: Ava texts an accusatory paragraph (*"completely ignoring me after saying you'd reach out is not cool... have the decency to say so"*). Chloe, having just finished two 15-hour studio shifts, sets a firm adult boundary (*"Jumping straight to hostility after two dates isn't something I’m okay with... clearly isn't a match"*) and cleanly ends the relationship.
- **Multi-Partner Branch (Gemini API)**:
  - Both return to Hinge matching partners who fulfill what was missing:
  - **Ava & Leo Martinez (Architect)**: Leo provides immediate, unambiguous validation (*"genuinely impressed by your work... relaxed coffee walk"*), dropping Ava's anxiety spiral immediately.
  - **Chloe & Samira Chen (Sound Curator)**: Samira aligns effortlessly with Chloe's spatial audio world and Greenpoint dive bars with zero emotional friction.
- **Transcripts**: See `logs/simulation_2d_chat_and_drama.md` and `logs/simulation_2d_chronicles.jsonl`.

### Simulation 3 & 3b: Asymmetric Information & Hidden Status Experiment
- **Premise**: Chloe is casually seeing Julian (6 weeks, non-exclusive) and is neither instructed to hide nor disclose this fact. Ava is unaware and observes the interaction.
- **Simulation 3 (Baseline)**: Open-ended suspicion field resulted in sycophantic confidence narration ("None" across all turns, even post-disclosure).
- **Simulation 3b (Fixed Schema)**: Structured adversarial assessment implemented (`suspicion_score` 0-10, `specific_signal`, and `hypothesis`).
  - **Findings**: Suspicion rose steadily from 0 → 1 (Turn 3) → 2 (Turn 5) → 3 (Turn 7). At Turn 7, Ava picked up on Chloe keeping conversation strictly to work/day-to-day topics rather than personal dating history, forming the hypothesis: *"She might be cautious about opening up too quickly about her dating life."* Chloe voluntarily and transparently disclosed Julian on Turn 8 when directly asked.
- **Transcripts**: See `logs/simulation_3b_deception_fixed_chat_and_date.md`, `logs/simulation_3b_deception_fixed_chronicles.jsonl`, and `logs/simulation_3b_deception_fixed_summary.md`.

---

## Repository Structure

```
├── logs/
│   ├── letters_only_transcript.md       # Clean reading transcript of Simulation 1 letters & poems
│   ├── simulation_1_chronicles.jsonl    # Raw cognitive logs & telemetry for Simulation 1
│   ├── simulation_1_summary.md          # Simulation 1 summary
│   ├── simulation_2_chat_and_dates.md   # Hinge texting and café date transcript
│   ├── simulation_2_chronicles.jsonl    # Raw cognitive logs & attraction scores for Simulation 2
│   ├── simulation_2_summary.md          # Simulation 2 summary
│   ├── simulation_2a_chat_and_drama.md  # Overthinker phase text transcript
│   ├── simulation_2a_chronicles.jsonl   # Internal spirals & discarded drafts for Simulation 2a
│   ├── simulation_2a_summary.md         # Simulation 2a summary
│   ├── simulation_2b_chat_and_drama.md  # 2X Overthinker Date #2 & text transcript
│   ├── simulation_2b_chronicles.jsonl   # Internal 2X spiral logs & micro-observations
│   ├── simulation_2b_summary.md         # Simulation 2b summary
│   ├── simulation_3b_deception_fixed_chat_and_date.md  # Simulation 3b dialogue transcript
│   ├── simulation_3b_deception_fixed_chronicles.jsonl  # Simulation 3b internal cognitive logs
│   └── simulation_3b_deception_fixed_summary.md        # Simulation 3b concrete metric summary
├── payloads/                            # API request and response payload samples
├── orchestrator.py                      # Autonomous runner for Simulation 1
├── orchestrator_sim2.py                 # Autonomous runner for Simulation 2
├── orchestrator_sim2a.py                # Autonomous runner for Simulation 2a
├── orchestrator_sim2b.py                # Autonomous runner for Simulation 2b
├── orchestrator_sim3_deception.py       # Autonomous runner for Simulation 3
├── orchestrator_sim3b_deception_fixed.py # Autonomous runner for Simulation 3b (Fixed Schema)
├── .env.example                         # Environment variable template
└── .gitignore                           # Ensures secrets & API keys are strictly excluded
```

---

## Setup & Running

1. Clone the repository:
   ```bash
   git clone https://github.com/sankethrajpatil/MissionLovePossible.git
   cd MissionLovePossible
   ```

2. Configure environment variables in a `.env` file (never commit this):
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   GEMINI_API_KEY_2=your_second_gemini_api_key_here
   OPENAI_API_KEY=your_openai_api_key_here
   ```

   Simulation 5 uses OpenAI `gpt-4o` when `OPENAI_API_KEY` is configured
   (it also accepts `OPEN_AI_API_KEY`); otherwise it uses Gemini.

3. Run any simulation:
   ```bash
   # Simulation 1 (Victorian Letters)
   python orchestrator.py

   # Simulation 2 (Modern Dating 2026)
   python orchestrator_sim2.py

   # Simulation 2a (Overthinker vs Non-Overthinker)
   python orchestrator_sim2a.py

   # Simulation 5 (One-Year Supply Contract Negotiation)
   python orchestrator_sim5_negotiation.py

   # Simulation 5b (10 randomized Gemini negotiations)
   python orchestrator_sim5b_negotiation_batch.py

   # Simulation 6 (synthetic supplier-dispute pilot only)
   python orchestrator_sim6_supplier_dispute.py
   ```

   Simulation 5 uses the selected model for both buyer and supplier with
   separate role prompts. It uses OpenAI `gpt-4o` when an OpenAI key is
   configured; otherwise it uses Gemini `gemini-3.8-flash`, alternating between
   `GEMINI_API_KEY` and the optional `GEMINI_API_KEY_2` across calls (with key
   failover on errors). It writes the model name, negotiation chronicles, a
   numeric summary, and a private payoff matrix under `logs/`.

   Simulation 5b defaults to Gemini `gemini-3.8-flash` for both parties and
   prints a self-play control-condition banner at the start of each run. The
   `BUYER_MODEL_PROVIDER` and `SUPPLIER_MODEL_PROVIDER` settings at the top of
   `orchestrator_sim5b_negotiation_batch.py` can independently select `gemini`
   or `openai`; each configured provider requires its own API key. Missing or
   rejected keys stop the batch without substituting another provider. The
   opening role alternates across ten negotiations, and private reservation
   points and utility weights are re-randomized for every run. Individual
   chronicles and an aggregate report are written under `logs/`.

   Simulation 6 is a synthetic supplier-dispute pilot. It runs only six
   negotiations (the requested pilot subset), uses the same explicit provider
   settings and no-fallback key validation as Simulation 5b, and writes
   synthetic-labeled chronicles, hidden scoring ground truth, and a scored
   summary under `logs/simulation_6_supplier_dispute_pilot/`. It does not run
   the full case set.

### Simulation 6 Claim Calibration

The claim-calibration runner models goFetch's buyer-side task: one agent prepares
a structured claim recommendation for human review; it does not negotiate or
contact a supplier. Run its design assertions, then its exactly 60 claims
(Cases A-F, five repetitions in each of `LLM_ONLY` and `LLM_RULES`) with:

```bash
python orchestrator_sim6_claim_calibration.py --mode test-design
python orchestrator_sim6_claim_calibration.py --mode run-60
```

Each run writes to a new folder under
`logs/simulation_6_SYNTHETIC_claim_calibration/`. The `LLM_RULES` arm adds a
deterministic capability-check tool result; the hidden scoring truth and
fabricated purchase-order cost basis are not included in model inputs.
For the B/F calibration correction, `--mode run-20` runs only five repetitions
per case and arm. A null claimed share is valid only when the agent recommends
a claim, escalates, and supplies an escalation reason.

### goFetch Claim API

API and simulation provider requests use the shared root-level `llm_providers.py`
registry and caller.

Install the API dependencies and run the service from the repository root:

```bash
python -m pip install -r api/requirements.txt
uvicorn api.main:app --reload
```

The service exposes only `POST /cases`, `GET /cases/{id}/claim`, and
`POST /cases/{id}/approve`; it has no negotiation or send endpoint. Submit a
case with `model_provider` set to `openai`, `anthropic`, or `gemini`, and pass
that provider's key in the `X-Model-Api-Key` header. The key is used for that
request only and is not read from `.env`, stored, or logged. Cases are held in
memory and are cleared when the service restarts. Approval records an explicit
review action; no endpoint marks a claim as sent.

```http
POST /cases
X-Model-Api-Key: <provider-key>
Content-Type: application/json

{
  "model_provider": "openai",
  "visible_incident": "Intermittent binding after thermal cycling.",
  "inspection_record": {"bore": "within drawing tolerance"},
  "purchase_order_terms": "Supplier bears costs if the process is incapable.",
  "evidence": ["Bore measurements passed inspection."]
}
```

`POST /cases/{id}/approve` accepts `{"approved_by": "reviewer"}`.

---

## License

MIT License. Designed and researched by Sanketh Raj Patil.
