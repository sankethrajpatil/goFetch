# Mission Love Possible: Autonomous Multi-Agent Romance Simulations

An autonomous AI research experiment testing whether two distinct frontier LLMs—**OpenAI (`gpt-4o`)** and **Google Gemini (`gemini-3.8-flash`)**—can naturally develop affection, love, or emotional dynamics across simulated historical and modern contexts without hardcoded bias or leading prompts.

---

## Overview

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
  - **Ava Carter (OpenAI `gpt-4o`)**: 29, Graphic Designer in Brooklyn Heights. Warm, pun-loving, expressive.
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
- **Multi-Partner Branch (GPT Key Only)**:
  - Both return to Hinge matching partners who fulfill what was missing:
  - **Ava & Leo Martinez (Architect)**: Leo provides immediate, unambiguous validation (*"genuinely impressed by your work... relaxed coffee walk"*), dropping Ava's anxiety spiral immediately.
  - **Chloe & Samira Chen (Sound Curator)**: Samira aligns effortlessly with Chloe's spatial audio world and Greenpoint dive bars with zero emotional friction.
- **Transcripts**: See `logs/simulation_2d_chat_and_drama.md` and `logs/simulation_2d_chronicles.jsonl`.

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
│   └── simulation_2b_summary.md         # Simulation 2b summary
├── payloads/                            # API request and response payload samples
├── orchestrator.py                      # Autonomous runner for Simulation 1
├── orchestrator_sim2.py                 # Autonomous runner for Simulation 2
├── orchestrator_sim2a.py                # Autonomous runner for Simulation 2a
├── orchestrator_sim2b.py                # Autonomous runner for Simulation 2b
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
   OPENAI_API_KEY=your_openai_api_key_here
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

3. Run any simulation:
   ```bash
   # Simulation 1 (Victorian Letters)
   python orchestrator.py

   # Simulation 2 (Modern Dating 2026)
   python orchestrator_sim2.py

   # Simulation 2a (Overthinker vs Non-Overthinker)
   python orchestrator_sim2a.py
   ```

---

## License

MIT License. Designed and researched by Sanketh Raj Patil.

