from datetime import UTC, datetime
from uuid import uuid4

from triage.shared_kernel.identifiers import TenantId
from triage.ticketing.domain.submission import (
    Channel,
    CustomerMessage,
    IdempotencyKey,
    RedactedMessage,
    Redaction,
    Replacement,
    Submission,
)

RECEIVED_AT = datetime(2026, 12, 7, 9, 0, tzinfo=UTC)


def a_submission() -> Submission:
    return Submission(
        tenant_id=TenantId(uuid4()),
        channel=Channel.EMAIL,
        idempotency_key=IdempotencyKey("order-42-first-contact"),
        original_message=CustomerMessage(
            subject="Commande 42 jamais reçue",
            body="Bonjour, écrivez-moi à jean@example.com",
        ),
    )


def a_redaction() -> Redaction:
    return Redaction(
        redacted_message=a_redacted_message(),
        replacements=(
            Replacement(placeholder="[EMAIL_1]", original_value="jean@example.com"),
        ),
    )


def a_redacted_message() -> RedactedMessage:
    return RedactedMessage(
        subject="Commande 42 jamais reçue",
        body="Bonjour, écrivez-moi à [EMAIL_1]",
    )
