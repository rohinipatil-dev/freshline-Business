"""Agent 2 - Voice Transcription Agent.

Downloads WhatsApp voice notes from Twilio and transcribes them with
Azure OpenAI Whisper. The transcript is then handled like typed text.
"""

from src.services.whisper_service import WhisperService
from src.utils.logger import get_logger

logger = get_logger(__name__)


class TranscriptionAgent:
    """Transcribes WhatsApp voice notes into text."""

    def __init__(self, whisper: WhisperService | None = None):
        self.whisper = whisper or WhisperService()

    def transcribe(self, audio_url: str) -> str:
        """Return the Whisper transcript for a Twilio media URL.

        Raises on download/API failures so the orchestrator can reply
        with a clear fallback message.
        """
        text = self.whisper.transcribe(audio_url)
        logger.info("Voice transcript (%d chars): %r", len(text), text[:120])
        return text
