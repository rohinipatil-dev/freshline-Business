"""Freshline Azure Functions — Python programming model v2."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone

import azure.functions as func

from shared import require_api_key, store_invoice_json

logger = logging.getLogger(__name__)

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)


@app.route(route="order-sync", methods=["POST"])
def order_sync(req: func.HttpRequest) -> func.HttpResponse:
    """Post-confirm hook: store invoice JSON + return sync receipt."""
    denied = require_api_key(req)
    if denied is not None:
        return denied

    try:
        body = req.get_json()
    except ValueError:
        return func.HttpResponse(
            '{"ok":false,"error":"invalid JSON body"}',
            status_code=400,
            mimetype="application/json",
        )

    if not isinstance(body, dict):
        return func.HttpResponse(
            '{"ok":false,"error":"body must be a JSON object"}',
            status_code=400,
            mimetype="application/json",
        )

    order_id = str(body.get("order_id") or "").strip()
    if not order_id:
        return func.HttpResponse(
            '{"ok":false,"error":"order_id is required"}',
            status_code=400,
            mimetype="application/json",
        )

    synced_at = datetime.now(timezone.utc).isoformat()
    try:
        invoice_result = store_invoice_json(body)
    except Exception:
        logger.exception("order-sync invoice store failed for %s", order_id)
        return func.HttpResponse(
            json.dumps(
                {
                    "ok": False,
                    "order_id": order_id,
                    "error": "invoice storage failed",
                    "synced_at": synced_at,
                }
            ),
            status_code=500,
            mimetype="application/json",
        )

    logger.info(
        "order-sync ok order_id=%s phone=%s total=%s blob=%s",
        order_id,
        body.get("phone"),
        body.get("total"),
        invoice_result.get("blob_uri"),
    )

    return func.HttpResponse(
        json.dumps(
            {
                "ok": True,
                "order_id": order_id,
                "synced_at": synced_at,
                "status": body.get("status") or "confirmed",
                "invoice": invoice_result,
            }
        ),
        status_code=200,
        mimetype="application/json",
    )


@app.route(route="invoice-generator", methods=["POST"])
def invoice_generator(req: func.HttpRequest) -> func.HttpResponse:
    """Store a finalized invoice JSON in Azure Blob Storage."""
    denied = require_api_key(req)
    if denied is not None:
        return denied

    try:
        body = req.get_json()
    except ValueError:
        return func.HttpResponse(
            '{"ok":false,"error":"invalid JSON body"}',
            status_code=400,
            mimetype="application/json",
        )

    if not isinstance(body, dict):
        return func.HttpResponse(
            '{"ok":false,"error":"body must be a JSON object"}',
            status_code=400,
            mimetype="application/json",
        )

    try:
        result = store_invoice_json(body)
    except ValueError as exc:
        return func.HttpResponse(
            json.dumps({"ok": False, "error": str(exc)}),
            status_code=400,
            mimetype="application/json",
        )
    except Exception:
        logger.exception("invoice-generator failed")
        return func.HttpResponse(
            '{"ok":false,"error":"invoice storage failed"}',
            status_code=500,
            mimetype="application/json",
        )

    return func.HttpResponse(
        json.dumps({"ok": True, **result}),
        status_code=200,
        mimetype="application/json",
    )
