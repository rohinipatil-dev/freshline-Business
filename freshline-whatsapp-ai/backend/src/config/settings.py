"""Application settings loaded from environment variables."""

import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv

# Load .env from the backend/ directory (no-op if the file doesn't exist).
# Container Apps injects env vars before process start; .env is for local only.
load_dotenv()


@dataclass(frozen=True)
class Settings:
    # Twilio
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_whatsapp_number: str = ""

    # Azure OpenAI
    azure_openai_endpoint: str = ""
    azure_openai_api_key: str = ""
    azure_openai_gpt_deployment: str = "gpt-5.1"
    azure_openai_whisper_deployment: str = "whisper"

    # Database
    database_url: str = ""

    # Dashboard
    dashboard_api_url: str = ""
    dashboard_api_key: str = ""

    # Azure Functions (post-confirm hooks)
    order_sync_url: str = ""
    invoice_generator_url: str = ""
    azure_function_key: str = ""


@lru_cache
def get_settings() -> Settings:
    """Read env at call time (not at class-definition time)."""
    return Settings(
        twilio_account_sid=os.getenv("TWILIO_ACCOUNT_SID", ""),
        twilio_auth_token=os.getenv("TWILIO_AUTH_TOKEN", ""),
        twilio_whatsapp_number=os.getenv("TWILIO_WHATSAPP_NUMBER", ""),
        azure_openai_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT", ""),
        azure_openai_api_key=os.getenv("AZURE_OPENAI_API_KEY", ""),
        azure_openai_gpt_deployment=os.getenv("AZURE_OPENAI_GPT_DEPLOYMENT", "gpt-5.1"),
        azure_openai_whisper_deployment=os.getenv(
            "AZURE_OPENAI_WHISPER_DEPLOYMENT", "whisper"
        ),
        database_url=os.getenv("DATABASE_URL", ""),
        dashboard_api_url=os.getenv("DASHBOARD_API_URL", ""),
        dashboard_api_key=os.getenv("DASHBOARD_API_KEY", ""),
        order_sync_url=os.getenv("ORDER_SYNC_URL", ""),
        invoice_generator_url=os.getenv("INVOICE_GENERATOR_URL", ""),
        azure_function_key=os.getenv("AZURE_FUNCTION_KEY", "")
        or os.getenv("DASHBOARD_API_KEY", ""),
    )
