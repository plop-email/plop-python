from __future__ import annotations

import asyncio
import time
from typing import Any

from plop_sdk._errors import PlopNotFoundError, PlopTimeoutError
from plop_sdk._http import AsyncHTTP, SyncHTTP
from plop_sdk._types import MessageDetail, MessageSummary


def _build_params(
    *,
    mailbox: str | None = None,
    tag: str | None = None,
    tags: str | None = None,
    q: str | None = None,
    limit: int | None = None,
    start: str | None = None,
    end: str | None = None,
    since: str | None = None,
    to: str | None = None,
    from_: str | None = None,
    subject: str | None = None,
) -> dict[str, Any] | None:
    params: dict[str, Any] = {}
    if mailbox is not None:
        params["mailbox"] = mailbox
    if tag is not None:
        params["tag"] = tag
    if tags is not None:
        params["tags"] = tags
    if q is not None:
        params["q"] = q
    if limit is not None:
        params["limit"] = limit
    if start is not None:
        params["start"] = start
    if end is not None:
        params["end"] = end
    if since is not None:
        params["since"] = since
    if to is not None:
        params["to"] = to
    if from_ is not None:
        params["from"] = from_
    if subject is not None:
        params["subject"] = subject
    return params or None


class Messages:
    """Synchronous message operations."""

    def __init__(self, http: SyncHTTP) -> None:
        self._http = http

    def list(
        self,
        *,
        mailbox: str | None = None,
        tag: str | None = None,
        tags: str | None = None,
        q: str | None = None,
        limit: int | None = None,
        start: str | None = None,
        end: str | None = None,
        since: str | None = None,
        to: str | None = None,
        from_: str | None = None,
        subject: str | None = None,
    ) -> list[MessageSummary]:
        """List messages with optional filters."""
        params = _build_params(
            mailbox=mailbox,
            tag=tag,
            tags=tags,
            q=q,
            limit=limit,
            start=start,
            end=end,
            since=since,
            to=to,
            from_=from_,
            subject=subject,
        )
        data = self._http.get("/v1/messages", params=params)
        return [MessageSummary.model_validate(item) for item in data["data"]]

    def get(self, message_id: str) -> MessageDetail:
        """Get a message by ID."""
        data = self._http.get(f"/v1/messages/{message_id}")
        return MessageDetail.model_validate(data["data"])

    def latest(
        self,
        *,
        mailbox: str | None = None,
        tag: str | None = None,
        tags: str | None = None,
        q: str | None = None,
        start: str | None = None,
        end: str | None = None,
        since: str | None = None,
        to: str | None = None,
        from_: str | None = None,
        subject: str | None = None,
    ) -> MessageDetail:
        """Get the latest message matching the given filters."""
        params = _build_params(
            mailbox=mailbox,
            tag=tag,
            tags=tags,
            q=q,
            start=start,
            end=end,
            since=since,
            to=to,
            from_=from_,
            subject=subject,
        )
        data = self._http.get("/v1/messages/latest", params=params)
        return MessageDetail.model_validate(data["data"])

    def wait_for(
        self,
        *,
        mailbox: str | None = None,
        tag: str | None = None,
        tags: str | None = None,
        q: str | None = None,
        start: str | None = None,
        end: str | None = None,
        since: str | None = None,
        to: str | None = None,
        from_: str | None = None,
        subject: str | None = None,
        timeout: float = 30,
        interval: float = 1.0,
    ) -> MessageDetail:
        """Poll for the latest message until found or timeout.

        Polls GET /v1/messages/latest repeatedly, ignoring 404 responses,
        until a matching message appears or the timeout is exceeded.

        Raises PlopTimeoutError if no message is found within the timeout.
        """
        deadline = time.monotonic() + timeout
        params = _build_params(
            mailbox=mailbox,
            tag=tag,
            tags=tags,
            q=q,
            start=start,
            end=end,
            since=since,
            to=to,
            from_=from_,
            subject=subject,
        )
        while True:
            try:
                data = self._http.get("/v1/messages/latest", params=params)
                return MessageDetail.model_validate(data["data"])
            except PlopNotFoundError:
                if time.monotonic() >= deadline:
                    raise PlopTimeoutError()
                time.sleep(min(interval, max(0, deadline - time.monotonic())))


class AsyncMessages:
    """Asynchronous message operations."""

    def __init__(self, http: AsyncHTTP) -> None:
        self._http = http

    async def list(
        self,
        *,
        mailbox: str | None = None,
        tag: str | None = None,
        tags: str | None = None,
        q: str | None = None,
        limit: int | None = None,
        start: str | None = None,
        end: str | None = None,
        since: str | None = None,
        to: str | None = None,
        from_: str | None = None,
        subject: str | None = None,
    ) -> list[MessageSummary]:
        """List messages with optional filters."""
        params = _build_params(
            mailbox=mailbox,
            tag=tag,
            tags=tags,
            q=q,
            limit=limit,
            start=start,
            end=end,
            since=since,
            to=to,
            from_=from_,
            subject=subject,
        )
        data = await self._http.get("/v1/messages", params=params)
        return [MessageSummary.model_validate(item) for item in data["data"]]

    async def get(self, message_id: str) -> MessageDetail:
        """Get a message by ID."""
        data = await self._http.get(f"/v1/messages/{message_id}")
        return MessageDetail.model_validate(data["data"])

    async def latest(
        self,
        *,
        mailbox: str | None = None,
        tag: str | None = None,
        tags: str | None = None,
        q: str | None = None,
        start: str | None = None,
        end: str | None = None,
        since: str | None = None,
        to: str | None = None,
        from_: str | None = None,
        subject: str | None = None,
    ) -> MessageDetail:
        """Get the latest message matching the given filters."""
        params = _build_params(
            mailbox=mailbox,
            tag=tag,
            tags=tags,
            q=q,
            start=start,
            end=end,
            since=since,
            to=to,
            from_=from_,
            subject=subject,
        )
        data = await self._http.get("/v1/messages/latest", params=params)
        return MessageDetail.model_validate(data["data"])

    async def wait_for(
        self,
        *,
        mailbox: str | None = None,
        tag: str | None = None,
        tags: str | None = None,
        q: str | None = None,
        start: str | None = None,
        end: str | None = None,
        since: str | None = None,
        to: str | None = None,
        from_: str | None = None,
        subject: str | None = None,
        timeout: float = 30,
        interval: float = 1.0,
    ) -> MessageDetail:
        """Poll for the latest message until found or timeout.

        Polls GET /v1/messages/latest repeatedly, ignoring 404 responses,
        until a matching message appears or the timeout is exceeded.

        Raises PlopTimeoutError if no message is found within the timeout.
        """
        deadline = asyncio.get_event_loop().time() + timeout
        params = _build_params(
            mailbox=mailbox,
            tag=tag,
            tags=tags,
            q=q,
            start=start,
            end=end,
            since=since,
            to=to,
            from_=from_,
            subject=subject,
        )
        while True:
            try:
                data = await self._http.get("/v1/messages/latest", params=params)
                return MessageDetail.model_validate(data["data"])
            except PlopNotFoundError:
                remaining = deadline - asyncio.get_event_loop().time()
                if remaining <= 0:
                    raise PlopTimeoutError()
                await asyncio.sleep(min(interval, remaining))
