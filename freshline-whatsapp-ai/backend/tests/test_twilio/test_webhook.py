"""Webhook mechanics tests: parsing, TwiML, and signature validation.

OrchestratorAgent.handle is stubbed so these tests never call the live
OpenAI API; orchestrator behavior is covered in tests/test_agents/.
"""

import pytest
from fastapi.testclient import TestClient
from twilio.request_validator import RequestValidator

from src.config.settings import get_settings
from src.main import app

client = TestClient(app)

WEBHOOK_PATH = "/freshline/whatsapp/webhook"
WEBHOOK_URL = f"http://testserver{WEBHOOK_PATH}"


@pytest.fixture(autouse=True)
def stub_orchestrator(monkeypatch):
    """Reply with a deterministic string derived from the parsed message."""

    def fake_handle(self, msg):
        return f"stub-reply type={msg['type']} payload={msg.get('payload', msg.get('body', ''))}"

    monkeypatch.setattr(
        "src.twilio.webhook.OrchestratorAgent.handle", fake_handle
    )


def _signed_post(data: dict):
    validator = RequestValidator(get_settings().twilio_auth_token)
    signature = validator.compute_signature(WEBHOOK_URL, data)
    return client.post(WEBHOOK_PATH, data=data, headers={"X-Twilio-Signature": signature})


def test_text_message_gets_twiml_reply():
    resp = _signed_post({"Body": "2 boxes of tomatoes", "From": "whatsapp:+971500000001"})
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("application/xml")
    assert "<Message>" in resp.text
    assert "stub-reply type=text payload=2 boxes of tomatoes" in resp.text


def test_voice_message_routed_as_voice():
    resp = _signed_post(
        {
            "MediaContentType0": "audio/ogg",
            "MediaUrl0": "https://api.twilio.com/media/ME123",
            "From": "whatsapp:+971500000001",
        }
    )
    assert resp.status_code == 200
    assert "stub-reply type=voice" in resp.text


def test_button_payload_routed_as_button():
    resp = _signed_post({"ButtonPayload": "confirm_order", "From": "whatsapp:+971500000001"})
    assert resp.status_code == 200
    assert "stub-reply type=button payload=confirm_order" in resp.text


def test_invalid_signature_is_rejected():
    resp = client.post(
        WEBHOOK_PATH,
        data={"Body": "hello", "From": "whatsapp:+971500000001"},
        headers={"X-Twilio-Signature": "forged-signature"},
    )
    assert resp.status_code == 403


def test_missing_signature_is_rejected():
    resp = client.post(WEBHOOK_PATH, data={"Body": "hello"})
    assert resp.status_code == 403
