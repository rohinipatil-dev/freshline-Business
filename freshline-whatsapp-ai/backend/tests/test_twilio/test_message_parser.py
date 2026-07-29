"""Tests for src.twilio.message_parser with simulated Twilio payloads."""

from src.twilio.message_parser import parse_message


def test_parse_text_message():
    msg = parse_message({"Body": "2 boxes of tomatoes", "From": "whatsapp:+971500000001"})
    assert msg == {
        "type": "text",
        "body": "2 boxes of tomatoes",
        "from": "whatsapp:+971500000001",
    }


def test_parse_voice_message():
    msg = parse_message(
        {
            "MediaContentType0": "audio/ogg",
            "MediaUrl0": "https://api.twilio.com/media/ME123",
            "From": "whatsapp:+971500000001",
        }
    )
    assert msg["type"] == "voice"
    assert msg["audio"] == "https://api.twilio.com/media/ME123"


def test_parse_button_payload():
    msg = parse_message({"ButtonPayload": "confirm_order", "From": "whatsapp:+971500000001"})
    assert msg["type"] == "button"
    assert msg["payload"] == "confirm_order"


def test_parse_list_picker_selection():
    msg = parse_message({"ListId": "slot_2", "From": "whatsapp:+971500000001"})
    assert msg["type"] == "list_picker"
    assert msg["payload"] == "slot_2"


def test_non_audio_media_falls_back_to_text():
    msg = parse_message(
        {
            "MediaContentType0": "image/jpeg",
            "MediaUrl0": "https://api.twilio.com/media/ME456",
            "Body": "photo of shelf",
            "From": "whatsapp:+971500000001",
        }
    )
    assert msg["type"] == "text"
