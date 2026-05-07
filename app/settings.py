from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    anthropic_api_key: str = ""
    anthropic_model: str = "claude-3-5-sonnet-latest"
    crm_provider: str = "memory"
    ghl_api_base_url: str = "https://services.leadconnectorhq.com"
    ghl_location_id: str = ""
    ghl_private_integration_token: str = ""
    slack_webhook_url: str = ""
