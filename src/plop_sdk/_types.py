from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


def _to_camel(name: str) -> str:
    parts = name.split("_")
    return parts[0] + "".join(word.capitalize() for word in parts[1:])


class _Base(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        alias_generator=_to_camel,
    )


class Mailbox(_Base):
    id: str
    name: str
    domain: str | None = None
    created_at: datetime
    updated_at: datetime
    address: str


class MessageHeader(_Base):
    name: str
    value: str


class MessageSummary(_Base):
    id: str
    mailbox_id: str
    mailbox: str
    mailbox_with_tag: str
    tag: str | None = None
    from_address: str = Field(alias="from")
    to: str
    subject: str | None = None
    received_at: datetime


class MessageDetail(MessageSummary):
    headers: list[MessageHeader] = []
    html_content: str | None = None
    text_content: str | None = None
    domain: str = ""
    tenant_subdomain: str | None = None
