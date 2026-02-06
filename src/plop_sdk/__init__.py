"""Plop Python SDK — receive and poll for emails in your tests and applications."""

from plop_sdk._client import AsyncPlop, Plop
from plop_sdk._errors import (
    PlopAuthError,
    PlopError,
    PlopForbiddenError,
    PlopNotFoundError,
    PlopTimeoutError,
)
from plop_sdk._types import Mailbox, MessageDetail, MessageHeader, MessageSummary

__all__ = [
    "AsyncPlop",
    "Mailbox",
    "MessageDetail",
    "MessageHeader",
    "MessageSummary",
    "Plop",
    "PlopAuthError",
    "PlopError",
    "PlopForbiddenError",
    "PlopNotFoundError",
    "PlopTimeoutError",
]
