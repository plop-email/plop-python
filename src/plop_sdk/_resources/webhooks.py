from __future__ import annotations

import hashlib
import hmac
import time
from typing import Any

from plop_sdk._http import AsyncHTTP, SyncHTTP
from plop_sdk._types import (
    DeleteResult,
    WebhookCreatedResponse,
    WebhookDelivery,
    WebhookEndpoint,
    WebhookToggleResult,
)


class Webhooks:
    """Synchronous webhook operations and signature verification."""

    def __init__(self, http: SyncHTTP | None = None) -> None:
        self._http = http

    def list(self) -> list[WebhookEndpoint]:
        """List all webhook endpoints."""
        assert self._http is not None
        data = self._http.get("/v1/webhooks")
        return [WebhookEndpoint.model_validate(item) for item in data["data"]]

    def create(
        self,
        *,
        url: str,
        description: str | None = None,
    ) -> WebhookCreatedResponse:
        """Create a new webhook endpoint."""
        assert self._http is not None
        body: dict[str, Any] = {"url": url}
        if description is not None:
            body["description"] = description
        resp = self._http.post("/v1/webhooks", json=body)
        return WebhookCreatedResponse.model_validate(resp.json()["data"])

    def delete(self, webhook_id: str) -> DeleteResult:
        """Delete a webhook endpoint."""
        assert self._http is not None
        resp = self._http.delete(f"/v1/webhooks/{webhook_id}")
        return DeleteResult.model_validate(resp.json()["data"])

    def toggle(self, webhook_id: str, *, active: bool) -> WebhookToggleResult:
        """Enable or disable a webhook endpoint."""
        assert self._http is not None
        resp = self._http.patch(
            f"/v1/webhooks/{webhook_id}", json={"active": active}
        )
        return WebhookToggleResult.model_validate(resp.json()["data"])

    def deliveries(
        self,
        webhook_id: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
    ) -> list[WebhookDelivery]:
        """List deliveries for a webhook endpoint."""
        assert self._http is not None
        params: dict[str, Any] = {}
        if limit is not None:
            params["limit"] = limit
        if offset is not None:
            params["offset"] = offset
        data = self._http.get(
            f"/v1/webhooks/{webhook_id}/deliveries", params=params or None
        )
        return [WebhookDelivery.model_validate(item) for item in data["data"]]

    def verify(
        self,
        *,
        secret: str,
        signature: str,
        body: str | bytes,
        tolerance: int = 300,
    ) -> bool:
        """Verify a webhook signature.

        Args:
            secret: The webhook signing secret (e.g. "whsec_...").
            signature: The X-Plop-Signature header value.
                Format: "t={timestamp},v1={hex_digest}"
            body: The raw request body (str or bytes).
            tolerance: Maximum age of the signature in seconds (default 300).

        Returns:
            True if the signature is valid and within tolerance.
        """
        try:
            parts = dict(part.split("=", 1) for part in signature.split(","))
        except ValueError:
            return False

        timestamp_str = parts.get("t")
        v1 = parts.get("v1")
        if timestamp_str is None or v1 is None:
            return False

        try:
            timestamp = int(timestamp_str)
        except ValueError:
            return False

        if abs(time.time() - timestamp) > tolerance:
            return False

        if isinstance(body, str):
            body = body.encode("utf-8")

        expected = hmac.new(
            secret.encode("utf-8"),
            f"{timestamp}.".encode() + body,
            hashlib.sha256,
        ).hexdigest()

        return hmac.compare_digest(expected, v1)


class AsyncWebhooks:
    """Asynchronous webhook operations and signature verification."""

    def __init__(self, http: AsyncHTTP | None = None) -> None:
        self._http = http

    async def list(self) -> list[WebhookEndpoint]:
        """List all webhook endpoints."""
        assert self._http is not None
        data = await self._http.get("/v1/webhooks")
        return [WebhookEndpoint.model_validate(item) for item in data["data"]]

    async def create(
        self,
        *,
        url: str,
        description: str | None = None,
    ) -> WebhookCreatedResponse:
        """Create a new webhook endpoint."""
        assert self._http is not None
        body: dict[str, Any] = {"url": url}
        if description is not None:
            body["description"] = description
        resp = await self._http.post("/v1/webhooks", json=body)
        return WebhookCreatedResponse.model_validate(resp.json()["data"])

    async def delete(self, webhook_id: str) -> DeleteResult:
        """Delete a webhook endpoint."""
        assert self._http is not None
        resp = await self._http.delete(f"/v1/webhooks/{webhook_id}")
        return DeleteResult.model_validate(resp.json()["data"])

    async def toggle(self, webhook_id: str, *, active: bool) -> WebhookToggleResult:
        """Enable or disable a webhook endpoint."""
        assert self._http is not None
        resp = await self._http.patch(
            f"/v1/webhooks/{webhook_id}", json={"active": active}
        )
        return WebhookToggleResult.model_validate(resp.json()["data"])

    async def deliveries(
        self,
        webhook_id: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
    ) -> list[WebhookDelivery]:
        """List deliveries for a webhook endpoint."""
        assert self._http is not None
        params: dict[str, Any] = {}
        if limit is not None:
            params["limit"] = limit
        if offset is not None:
            params["offset"] = offset
        data = await self._http.get(
            f"/v1/webhooks/{webhook_id}/deliveries", params=params or None
        )
        return [WebhookDelivery.model_validate(item) for item in data["data"]]

    def verify(
        self,
        *,
        secret: str,
        signature: str,
        body: str | bytes,
        tolerance: int = 300,
    ) -> bool:
        """Verify a webhook signature (synchronous, no I/O needed)."""
        try:
            parts = dict(part.split("=", 1) for part in signature.split(","))
        except ValueError:
            return False

        timestamp_str = parts.get("t")
        v1 = parts.get("v1")
        if timestamp_str is None or v1 is None:
            return False

        try:
            timestamp = int(timestamp_str)
        except ValueError:
            return False

        if abs(time.time() - timestamp) > tolerance:
            return False

        if isinstance(body, str):
            body = body.encode("utf-8")

        expected = hmac.new(
            secret.encode("utf-8"),
            f"{timestamp}.".encode() + body,
            hashlib.sha256,
        ).hexdigest()

        return hmac.compare_digest(expected, v1)
