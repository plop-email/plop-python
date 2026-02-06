from __future__ import annotations

import hashlib
import hmac
import time

from plop_sdk import Plop
from tests.conftest import API_KEY, BASE_URL


def _make_signature(
    secret: str, body: str | bytes, timestamp: int | None = None
) -> str:
    if timestamp is None:
        timestamp = int(time.time())
    if isinstance(body, str):
        body = body.encode("utf-8")
    mac = hmac.new(
        secret.encode("utf-8"),
        f"{timestamp}.".encode() + body,
        hashlib.sha256,
    ).hexdigest()
    return f"t={timestamp},v1={mac}"


class TestWebhookVerification:
    def setup_method(self) -> None:
        self.client = Plop(api_key=API_KEY, base_url=BASE_URL)
        self.secret = "whsec_test_secret_123"
        self.body = '{"event":"message.received","data":{}}'

    def teardown_method(self) -> None:
        self.client.close()

    def test_valid_signature(self):
        ts = int(time.time())
        sig = _make_signature(self.secret, self.body, ts)
        assert (
            self.client.webhooks.verify(
                secret=self.secret, signature=sig, body=self.body
            )
            is True
        )

    def test_valid_signature_bytes_body(self):
        ts = int(time.time())
        body_bytes = self.body.encode("utf-8")
        sig = _make_signature(self.secret, body_bytes, ts)
        assert (
            self.client.webhooks.verify(
                secret=self.secret, signature=sig, body=body_bytes
            )
            is True
        )

    def test_wrong_secret(self):
        ts = int(time.time())
        sig = _make_signature(self.secret, self.body, ts)
        assert (
            self.client.webhooks.verify(
                secret="whsec_wrong_secret", signature=sig, body=self.body
            )
            is False
        )

    def test_tampered_body(self):
        ts = int(time.time())
        sig = _make_signature(self.secret, self.body, ts)
        assert (
            self.client.webhooks.verify(
                secret=self.secret, signature=sig, body='{"tampered": true}'
            )
            is False
        )

    def test_expired_signature(self):
        old_ts = int(time.time()) - 600  # 10 minutes ago
        sig = _make_signature(self.secret, self.body, old_ts)
        assert (
            self.client.webhooks.verify(
                secret=self.secret, signature=sig, body=self.body
            )
            is False
        )

    def test_custom_tolerance(self):
        old_ts = int(time.time()) - 600
        sig = _make_signature(self.secret, self.body, old_ts)
        assert (
            self.client.webhooks.verify(
                secret=self.secret, signature=sig, body=self.body, tolerance=3600
            )
            is True
        )

    def test_malformed_signature_no_v1(self):
        assert (
            self.client.webhooks.verify(
                secret=self.secret, signature="t=12345", body=self.body
            )
            is False
        )

    def test_malformed_signature_no_t(self):
        assert (
            self.client.webhooks.verify(
                secret=self.secret, signature="v1=abcdef", body=self.body
            )
            is False
        )

    def test_malformed_signature_garbage(self):
        assert (
            self.client.webhooks.verify(
                secret=self.secret, signature="garbage", body=self.body
            )
            is False
        )

    def test_empty_signature(self):
        assert (
            self.client.webhooks.verify(
                secret=self.secret, signature="", body=self.body
            )
            is False
        )

    def test_invalid_timestamp(self):
        assert (
            self.client.webhooks.verify(
                secret=self.secret, signature="t=notanumber,v1=abc", body=self.body
            )
            is False
        )
