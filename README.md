# AI Receptionist Reference

Client-agnostic reference implementation for a Vapi → FastAPI → AI classifier → CRM pipeline.

```mermaid
flowchart LR
  A[Vapi voice call] --> B[FastAPI webhook]
  B --> C[Pydantic validation]
  C --> D[Claude intent classifier]
  D --> E{Qualified lead?}
  E -- yes --> F[CRM adapter]
  E -- no/unclear --> G[Slack escalation]
  F --> H[Pipeline result]
```

## What this demonstrates

- Vapi-compatible webhook handler in FastAPI
- Strict Pydantic request/response models
- Claude-powered intent classification
- Generic CRM interface with a GoHighLevel adapter example
- Retry-once behavior around CRM writes
- Human escalation for ambiguous or failed calls
- No client-specific names, data, or secrets

## Stack

- Python 3.11+
- FastAPI
- Pydantic v2
- Anthropic Claude API
- httpx
- GoHighLevel-compatible CRM adapter

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Test with the sample payload:

```bash
curl -X POST http://127.0.0.1:8000/webhooks/vapi \
  -H 'Content-Type: application/json' \
  --data @examples/vapi_payload.json
```

## Configuration

Copy `.env.example` to `.env` and fill in provider credentials locally. Do not commit `.env`.

## Notes

This repo is intentionally generic. It shows the architecture and implementation pattern without exposing private client workflows or production credentials.

---

Built by Iggy Zulaica (MZ Business Integrations)
