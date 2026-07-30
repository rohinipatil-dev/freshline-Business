"""Persist invoice JSON to Azure Blob Storage."""

from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timezone

from azure.storage.blob import BlobServiceClient, ContentSettings

logger = logging.getLogger(__name__)

INVOICE_CONTAINER = os.environ.get("INVOICE_CONTAINER", "invoices")


def _connection_string() -> str:
    return (
        os.environ.get("AZURE_STORAGE_CONNECTION_STRING")
        or os.environ.get("AzureWebJobsStorage")
        or ""
    )


def store_invoice_json(invoice: dict) -> dict:
    """Write invoice JSON to blob storage. Returns metadata including blob URI."""
    order_id = str(invoice.get("order_id") or "").strip()
    if not order_id:
        raise ValueError("invoice.order_id is required")

    payload = dict(invoice)
    payload.setdefault("stored_at", datetime.now(timezone.utc).isoformat())

    conn = _connection_string()
    if not conn or conn == "UseDevelopmentStorage=true":
        # Local / missing storage: keep payload in response only (no durable write).
        logger.warning("No durable blob storage configured; skipping blob write for %s", order_id)
        return {
            "order_id": order_id,
            "blob_uri": None,
            "stored": False,
            "reason": "storage_not_configured",
            "invoice": payload,
        }

    blob_name = f"{order_id}.json"
    service = BlobServiceClient.from_connection_string(conn)
    container = service.get_container_client(INVOICE_CONTAINER)
    try:
        container.create_container()
    except Exception:
        # Already exists or no permission to create — continue and try upload.
        pass

    blob = container.get_blob_client(blob_name)
    body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
    blob.upload_blob(
        body,
        overwrite=True,
        content_settings=ContentSettings(content_type="application/json"),
    )
    uri = blob.url
    logger.info("Stored invoice %s at %s", order_id, uri)
    return {
        "order_id": order_id,
        "blob_uri": uri,
        "stored": True,
        "container": INVOICE_CONTAINER,
        "blob_name": blob_name,
    }
