# goFetch

Supplier claim review for buyers who get bad parts.

goFetch turns a failed-part incident, plus the inspection and purchase-order facts you already have, into a claim recommendation for a human to review. It does not contact or negotiate with your supplier, and it never sends anything on your behalf.

**MVP:** get paid back for bad parts a supplier delivered that still fail after passing inspection.

## Before you start

**You need:**
- Python 3.11+ to run the service (it runs locally today; there is no hosted version yet)
- Your own API key for one LLM provider: OpenAI, Anthropic, or Google Gemini
- The facts of the case already in hand. goFetch reviews a case you bring to it; it does not gather incident data, inspection records, or PO terms for you.

**What you give it** (`POST /cases`):
- `model_provider`: `openai`, `anthropic`, or `gemini`
- `visible_incident`: what failed, in your words
- `inspection_record`: what passed inspection, and how
- `purchase_order_terms`: the PO language that supports a claim
- `evidence`: the supporting facts you have
- your provider key, in the `X-Model-Api-Key` header. Used once, never stored or logged.

**What you get back:**
- immediately: a `case_id` and a URL to poll for the recommendation
- from `GET /cases/{id}/claim`: whether a claim is recommended, what share of cost to claim from the supplier, which of your evidence supports it, a 0-10 confidence score, and whether the model thinks a human should decide instead
- after you review it, `POST /cases/{id}/approve` records who approved it. goFetch stops there. You file the claim with your supplier yourself.

```mermaid
flowchart TD
    A["Before you start:\nincident + inspection record\n+ PO terms + evidence"] --> B["POST /cases\n(X-Model-Api-Key header)"]
    B --> C["LLM reviews the case\n(openai / anthropic / gemini)"]
    C --> D["Recommendation stored\ncase_id returned"]
    D --> E["GET /cases/id/claim\nview the recommendation"]
    E --> F{"Human reviews"}
    F -->|approve| G["POST /cases/id/approve\napproved_by recorded"]
    F -->|reject or escalate| H["No claim filed here"]
    G --> I["Stops here.\nNo send endpoint.\nYou file the claim yourself."]
```

## Run the Claim API

```bash
python -m pip install -r requirements.txt
uvicorn api.main:app --reload
```

Full field-by-field reference, generated from the code and always current: once running, open `http://127.0.0.1:8000/docs`.

**Endpoints:**
- `POST /cases`: submit a case, get a recommendation back
- `GET /cases/{id}/claim`: retrieve that recommendation
- `POST /cases/{id}/approve`: record a human's approval decision

Cases are held in memory and cleared on restart. There is no database yet.

**Example request:** see [examples/sample_case.json](./examples/sample_case.json) (synthetic data, not a real customer's).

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

`POST /cases/{id}/approve` takes `{"approved_by": "reviewer"}`.

## Repository structure

```text
├── api/              # The Claim API: FastAPI service and its tests
├── examples/         # Sample request body
├── llm_providers.py  # Shared OpenAI / Anthropic / Gemini request layer
├── research/         # Internal evaluation harness, see docs/RESEARCH.md
├── logs/             # Evaluation run output, not product data
├── LICENSE
├── PROJECT_LOG.md
└── requirements.txt
```

## License

All rights reserved. See [LICENSE](./LICENSE).

## Project history

The provider layer and claim-calibration evidence behind this API came out of an internal multi-agent research project. That history, and how to run the evaluation harness, is documented separately in [docs/RESEARCH.md](./docs/RESEARCH.md). It is not required reading to use the API above.
