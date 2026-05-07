import asyncio
import httpx
from fastapi import FastAPI, HTTPException
from .classifier import IntentClassifier
from .crm import CrmClient, GoHighLevelCrmClient, InMemoryCrmClient
from .models import LeadCreate, LeadIntent, PipelineResult, VapiCall
from .settings import Settings

app = FastAPI(title="AI Receptionist Reference", version="1.0.0")
settings = Settings()


def crm_client() -> CrmClient:
    if settings.crm_provider.lower() == "ghl":
        return GoHighLevelCrmClient(
            settings.ghl_api_base_url,
            settings.ghl_private_integration_token,
            settings.ghl_location_id,
        )
    return InMemoryCrmClient()


async def escalate(message: str) -> None:
    if not settings.slack_webhook_url:
        return
    async with httpx.AsyncClient(timeout=10) as client:
        await client.post(settings.slack_webhook_url, json={"text": message})


async def retry_once(operation):
    try:
        return await operation()
    except Exception:
        await asyncio.sleep(0.5)
        return await operation()


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/webhooks/vapi", response_model=PipelineResult)
async def handle_vapi_call(call: VapiCall) -> PipelineResult:
    if not settings.anthropic_api_key:
        raise HTTPException(status_code=500, detail="ANTHROPIC_API_KEY is not configured")

    classifier = IntentClassifier(settings.anthropic_api_key, settings.anthropic_model)
    classification = await asyncio.to_thread(classifier.classify, call.transcript)

    if classification.intent in {LeadIntent.needs_human, LeadIntent.not_a_lead}:
        await escalate(f"Voice call needs review: {call.call_id} - {classification.summary}")
        return PipelineResult(
            call_id=call.call_id,
            accepted=False,
            intent=classification.intent,
            escalated=True,
            reason=classification.next_step,
        )

    lead = LeadCreate(
        name=call.caller_name,
        phone=call.caller_phone,
        email=call.caller_email,
        intent=classification.intent,
        summary=classification.summary,
        raw_transcript=call.transcript,
    )

    try:
        record_id = await retry_once(lambda: crm_client().create_or_update_lead(lead))
    except Exception as exc:
        await escalate(f"CRM push failed after retry for call {call.call_id}: {type(exc).__name__}")
        return PipelineResult(
            call_id=call.call_id,
            accepted=False,
            intent=classification.intent,
            escalated=True,
            reason="crm_push_failed",
        )

    return PipelineResult(call_id=call.call_id, accepted=True, intent=classification.intent, crm_record_id=record_id)
