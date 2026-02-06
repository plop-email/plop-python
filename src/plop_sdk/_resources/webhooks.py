from __future__ import annotations

import hashlib
import hmac
import time


class Webhooks:
    """Webhook signature verification. No HTTP client needed."""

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
