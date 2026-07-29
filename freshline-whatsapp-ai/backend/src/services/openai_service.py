"""Azure OpenAI GPT-4o service for intent classification and extraction."""

import json

from openai import OpenAI

from src.config.settings import get_settings


class OpenAIService:
    """Wraps Azure OpenAI chat completions (via the version-less v1 API)."""

    def __init__(self):
        self.settings = get_settings()
        self._client: OpenAI | None = None

    @property
    def is_configured(self) -> bool:
        return bool(self.settings.azure_openai_endpoint and self.settings.azure_openai_api_key)

    @property
    def client(self) -> OpenAI:
        if self._client is None:
            endpoint = self.settings.azure_openai_endpoint.rstrip("/")
            self._client = OpenAI(
                base_url=f"{endpoint}/openai/v1/",
                api_key=self.settings.azure_openai_api_key,
            )
        return self._client

    def complete_json(self, system_prompt: str, user_message: str) -> dict:
        """Run a chat completion that must return a JSON object."""
        # Note: no temperature parameter - the gpt-5 model family only
        # accepts the default and rejects explicit values.
        response = self.client.chat.completions.create(
            model=self.settings.azure_openai_gpt_deployment,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
        )
        return json.loads(response.choices[0].message.content)
