import json
from anthropic import Anthropic
from .models import Classification, LeadIntent

SYSTEM_PROMPT = """Classify inbound voice transcripts for a service business.
Return strict JSON with: intent, confidence, summary, next_step.
Valid intents: book_appointment, request_quote, support_request, not_a_lead, needs_human.
Escalate ambiguous, angry, legal, billing, or unsafe calls to needs_human.
"""


class IntentClassifier:
    def __init__(self, api_key: str, model: str) -> None:
        self.client = Anthropic(api_key=api_key)
        self.model = model

    def classify(self, transcript: str) -> Classification:
        response = self.client.messages.create(
            model=self.model,
            max_tokens=300,
            temperature=0,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": transcript}],
        )
        text = response.content[0].text
        data = json.loads(text)
        parsed = Classification.model_validate(data)
        if parsed.confidence < 0.55:
            return parsed.model_copy(update={"intent": LeadIntent.needs_human})
        return parsed
