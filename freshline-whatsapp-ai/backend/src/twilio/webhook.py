"""Twilio WhatsApp webhook endpoint.

Receives all inbound WhatsApp messages (text, voice, button clicks,
list picker selections), validates the Twilio signature, and hands the
parsed message to the Orchestrator Agent. Replies are returned as TwiML.
"""

from fastapi import APIRouter, HTTPException, Request, Response
from twilio.request_validator import RequestValidator
from twilio.twiml.messaging_response import MessagingResponse

from src.agents.orchestrator_agent import OrchestratorAgent
from src.config.settings import get_settings
from src.db.message_log import log_message
from src.twilio.message_parser import parse_message
from src.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()


def _public_url(request: Request) -> str:
    """Reconstruct the request URL as Twilio sees it.

    Behind a tunnel/proxy (cloudflared, ngrok, Container Apps ingress) the
    app receives plain HTTP; Twilio signed the public HTTPS URL, so honor
    the X-Forwarded-Proto header when present.
    """
    url = str(request.url)
    if request.headers.get("x-forwarded-proto") == "https" and url.startswith("http://"):
        url = "https://" + url[len("http://"):]
    return url


@router.post("/freshline/whatsapp/webhook")
async def whatsapp_webhook(request: Request):
    """Entry point for all Twilio WhatsApp events."""
    form = dict(await request.form())

    validator = RequestValidator(get_settings().twilio_auth_token)
    signature = request.headers.get("X-Twilio-Signature", "")
    if not validator.validate(_public_url(request), form, signature):
        logger.warning("Rejected webhook call: invalid Twilio signature")
        raise HTTPException(status_code=403, detail="Invalid Twilio signature")

    msg = parse_message(form)
    phone = msg.get("from") or "unknown"
    logger.info("Inbound %s message from %s", msg["type"], phone)
    log_message(phone, "in", msg["type"], msg.get("body") or msg.get("payload") or msg.get("audio") or "")

    reply_text = OrchestratorAgent().handle(msg)

    # For voice notes the inbound log starts as the media URL; once the
    # reply includes "I heard: ...", the transcript is also in the outbound log.
    log_message(phone, "out", "reply", reply_text)

    twiml = MessagingResponse()
    twiml.message(reply_text)
    return Response(content=str(twiml), media_type="application/xml")
