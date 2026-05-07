from abc import ABC, abstractmethod
import httpx
from .models import LeadCreate


class CrmClient(ABC):
    @abstractmethod
    async def create_or_update_lead(self, lead: LeadCreate) -> str:
        raise NotImplementedError


class GoHighLevelCrmClient(CrmClient):
    def __init__(self, base_url: str, token: str, location_id: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.location_id = location_id

    async def create_or_update_lead(self, lead: LeadCreate) -> str:
        payload = {
            "locationId": self.location_id,
            "name": lead.name or "Voice AI Lead",
            "phone": lead.phone,
            "email": str(lead.email) if lead.email else None,
            "source": lead.source,
            "customFields": [
                {"key": "intent", "field_value": lead.intent.value},
                {"key": "summary", "field_value": lead.summary},
            ],
        }
        headers = {"Authorization": f"Bearer {self.token}", "Version": "2021-07-28"}
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(f"{self.base_url}/contacts/", json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            return data.get("contact", {}).get("id") or data.get("id", "created")


class InMemoryCrmClient(CrmClient):
    async def create_or_update_lead(self, lead: LeadCreate) -> str:
        return f"demo-{abs(hash(lead.raw_transcript))}"
