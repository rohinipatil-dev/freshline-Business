"""Simple shared-secret auth for function HTTP triggers."""

from __future__ import annotations

import os

import azure.functions as func


def require_api_key(req: func.HttpRequest) -> func.HttpResponse | None:
    """Return an error response when the API key is missing/wrong; else None."""
    expected = (os.environ.get("FUNCTION_API_KEY") or os.environ.get("DASHBOARD_API_KEY") or "").strip()
    if not expected:
        # Misconfigured function app — fail closed in production-like envs.
        return func.HttpResponse(
            '{"ok":false,"error":"FUNCTION_API_KEY is not configured"}',
            status_code=500,
            mimetype="application/json",
        )

    provided = (
        req.headers.get("x-api-key")
        or req.headers.get("X-API-Key")
        or req.params.get("code")
        or ""
    ).strip()
    if provided != expected:
        return func.HttpResponse(
            '{"ok":false,"error":"unauthorized"}',
            status_code=401,
            mimetype="application/json",
        )
    return None
