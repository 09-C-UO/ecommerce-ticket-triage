from dataclasses import dataclass
from enum import StrEnum

from triage.shared_kernel.identifiers import TenantId


class Channel(StrEnum):
    EMAIL = "email"
    WEB_FORM = "web_form"


@dataclass(frozen=True, slots=True)
class IdempotencyKey:
    value: str


@dataclass(frozen=True, slots=True)
class CustomerMessage:
    subject: str
    body: str


@dataclass(frozen=True, slots=True)
class Replacement:
    placeholder: str
    original_value: str


@dataclass(frozen=True, slots=True)
class RedactedMessage:
    subject: str
    body: str


@dataclass(frozen=True, slots=True)
class Redaction:
    """The redacted message, and the original values that never leave ticketing."""

    redacted_message: RedactedMessage
    replacements: tuple[Replacement, ...]


@dataclass(frozen=True, slots=True)
class Submission:
    tenant_id: TenantId
    channel: Channel
    idempotency_key: IdempotencyKey
    original_message: CustomerMessage
