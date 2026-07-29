"""Tests for WhisperService and TranscriptionAgent (mocked HTTP/OpenAI)."""

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from src.agents.transcription_agent import TranscriptionAgent
from src.services.whisper_service import WhisperService


def _service_with(settings: dict) -> WhisperService:
    service = WhisperService()
    defaults = {
        "azure_openai_endpoint": "https://example.openai.azure.com",
        "azure_openai_api_key": "key",
        "azure_openai_whisper_deployment": "whisper",
        "twilio_account_sid": "ACxxx",
        "twilio_auth_token": "token",
    }
    defaults.update(settings)
    service.settings = SimpleNamespace(**defaults)
    return service


def test_whisper_not_configured_raises():
    service = _service_with(
        {
            "azure_openai_endpoint": "",
            "azure_openai_api_key": "",
            "azure_openai_whisper_deployment": "",
        }
    )
    assert service.is_configured is False
    with pytest.raises(RuntimeError, match="not configured"):
        service.transcribe(
            "https://api.twilio.com/2010-04-01/Accounts/ACxxx/Messages/MMxxx/Media/MExxx"
        )


def test_whisper_rejects_non_twilio_url():
    service = _service_with({})
    with pytest.raises(ValueError, match="non-Twilio"):
        service.transcribe("https://evil.example/audio.ogg")


def test_whisper_downloads_and_transcribes():
    service = _service_with({})

    fake_response = MagicMock()
    fake_response.content = b"fake-ogg-bytes"
    fake_response.headers = {"content-type": "audio/ogg"}
    fake_response.raise_for_status = MagicMock()

    fake_client = MagicMock()
    fake_client.__enter__.return_value = fake_client
    fake_client.__exit__.return_value = None
    fake_client.get.return_value = fake_response

    mock_openai = MagicMock()
    mock_openai.audio.transcriptions.create.return_value = MagicMock(
        text="2 boxes of tomatoes"
    )
    service._client = mock_openai

    with patch("src.services.whisper_service.httpx.Client", return_value=fake_client):
        text = service.transcribe(
            "https://api.twilio.com/2010-04-01/Accounts/ACxxx/Messages/MMxxx/Media/MExxx"
        )

    assert text == "2 boxes of tomatoes"
    fake_client.get.assert_called_once()
    assert mock_openai.audio.transcriptions.create.called


def test_transcription_agent_delegates():
    mock_whisper = MagicMock()
    mock_whisper.transcribe.return_value = "  empty the cart  "
    agent = TranscriptionAgent(whisper=mock_whisper)
    assert agent.transcribe("https://api.twilio.com/media/ME1") == "  empty the cart  "
    mock_whisper.transcribe.assert_called_once_with("https://api.twilio.com/media/ME1")
