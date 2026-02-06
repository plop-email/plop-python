from __future__ import annotations

from plop_sdk._http import AsyncHTTP, SyncHTTP
from plop_sdk._types import Mailbox


class Mailboxes:
    """Synchronous mailbox operations."""

    def __init__(self, http: SyncHTTP) -> None:
        self._http = http

    def list(self, *, mailbox: str | None = None) -> list[Mailbox]:
        """List mailboxes, optionally filtered by local part or full address."""
        params: dict[str, str] = {}
        if mailbox is not None:
            params["mailbox"] = mailbox
        data = self._http.get("/v1/mailboxes", params=params or None)
        return [Mailbox.model_validate(item) for item in data["data"]]


class AsyncMailboxes:
    """Asynchronous mailbox operations."""

    def __init__(self, http: AsyncHTTP) -> None:
        self._http = http

    async def list(self, *, mailbox: str | None = None) -> list[Mailbox]:
        """List mailboxes, optionally filtered by local part or full address."""
        params: dict[str, str] = {}
        if mailbox is not None:
            params["mailbox"] = mailbox
        data = await self._http.get("/v1/mailboxes", params=params or None)
        return [Mailbox.model_validate(item) for item in data["data"]]
