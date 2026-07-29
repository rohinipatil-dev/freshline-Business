"""Azure OpenAI Whisper transcription service."""

from __future__ import annotations

import io
from urllib.parse import urlparse

import httpx
from openai import AzureOpenAI

from src.config.settings import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

# Twilio WhatsApp voice notes are typically OGG/Opus; Whisper accepts these.
_CONTENT_TYPE_EXT = {
    "audio/ogg": "ogg",
    "audio/opus": "ogg",
    "audio/mpeg": "mp3",
    "audio/mp3": "mp3",
    "audio/mp4": "mp4",
    "audio/m4a": "m4a",
    "audio/wav": "wav",
    "audio/x-wav": "wav",
    "audio/webm": "webm",
    "video/mp4": "mp4",  # some WhatsApp voice wrappers
}

# Whisper on Azure OpenAI still uses the classic deployments API (not the
# version-less /openai/v1 path that chat completions use).
_WHISPER_API_VERSION = "2024-06-01"


class WhisperService:
    """Wraps Azure OpenAI Whisper for voice note transcription."""

    def __init__(self):
        self.settings = get_settings()
        self._client: AzureOpenAI | None = None

    @property
    def is_configured(self) -> bool:
        return bool(
            self.settings.azure_openai_endpoint
            and self.settings.azure_openai_api_key
            and self.settings.azure_openai_whisper_deployment
        )

    @property
    def client(self) -> AzureOpenAI:
        if self._client is None:
            self._client = AzureOpenAI(
                azure_endpoint=self.settings.azure_openai_endpoint.rstrip("/"),
                api_key=self.settings.azure_openai_api_key,
                api_version=_WHISPER_API_VERSION,
            )
        return self._client

    def transcribe(self, audio_url: str) -> str:
        """Download audio from Twilio and transcribe it with Whisper.

        Twilio media URLs require HTTP Basic auth (Account SID + Auth Token)
        and usually redirect once to the actual CDN object.
        """
        if not self.is_configured:
            raise RuntimeError("Azure OpenAI Whisper is not configured")
        if not audio_url:
            raise ValueError("audio_url is required")

        audio_bytes, content_type = self._download_twilio_media(audio_url)
        ext = _CONTENT_TYPE_EXT.get(content_type.split(";")[0].strip().lower(), "ogg")
        filename = f"voice.{ext}"

        logger.info(
            "Transcribing %s (%d bytes, %s) via deployment %s",
            filename,
            len(audio_bytes),
            content_type,
            self.settings.azure_openai_whisper_deployment,
        )

        # The SDK expects a file-like object with a name so it can infer format.
        audio_file = io.BytesIO(audio_bytes)
        audio_file.name = filename

        result = self.client.audio.transcriptions.create(
            model=self.settings.azure_openai_whisper_deployment,
            file=audio_file,
        )
        text = (getattr(result, "text", None) or str(result) or "").strip()
        return text

    def _download_twilio_media(self, audio_url: str) -> tuple[bytes, str]:
        """Fetch Twilio media with Basic auth; follow redirects."""
        sid = self.settings.twilio_account_sid
        token = self.settings.twilio_auth_token
        if not sid or not token:
            raise RuntimeError("Twilio credentials are required to download voice media")

        # Only allow Twilio hosts (or their CDN redirects after the first hop).
        host = urlparse(audio_url).hostname or ""
        if "twilio.com" not in host and "twiliousercontent.com" not in host:
            raise ValueError(f"Refusing to download non-Twilio media URL: {host}")

        with httpx.Client(
            auth=(sid, token),
            follow_redirects=True,
            timeout=60.0,
        ) as client:
            response = client.get(audio_url)
            response.raise_for_status()
            content_type = response.headers.get("content-type", "audio/ogg")
            return response.content, content_type
