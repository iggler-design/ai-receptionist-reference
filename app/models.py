from enum import StrEnum
from typing import Any
from pydantic import BaseModel, EmailStr, Field


class LeadIntent(StrEnum):
    book_appointment = "book_appointment"
    request_quote = "request_quote"
    support_request = "support_request"
    not_a_lead = "not_a_lead"
    needs_human = "needs_human"


class VapiCall(BaseModel):
    call_id: str = Field(..., min_length=3)
    transcript: str = Field(..., min_length=1)
    caller_phone: str | None = None
    caller_name: str | None = None
    caller_email: EmailStr | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class Classification(BaseModel):
    intent: LeadIntent
    confidence: float = Field(..., ge=0, le=1)
    summary: str = Field(..., min_length=3)
    next_step: str = Field(..., min_length=3)


class LeadCreate(BaseModel):
    source: str = "voice_ai"
    name: str | None = None
    phone: str | None = None
    email: EmailStr | None = None
    intent: LeadIntent
    summary: str
    raw_transcript: str


class PipelineResult(BaseModel):
    call_id: str
    accepted: bool
    intent: LeadIntent
    crm_record_id: str | None = None
    escalated: bool = False
    reason: str | None = None
