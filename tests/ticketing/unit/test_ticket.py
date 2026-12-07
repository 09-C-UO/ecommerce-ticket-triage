from datetime import UTC, datetime
from uuid import uuid4

from triage.shared_kernel.identifiers import TenantId, TicketId
from triage.ticketing.domain.events import TicketReceived
from triage.ticketing.domain.submission import (
    Channel,
    CustomerMessage,
    IdempotencyKey,
    RedactedMessage,
    Replacement,
    Submission,
)
from triage.ticketing.domain.ticket import Ticket
from triage.ticketing.domain.ticket_status import TicketStatus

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


def a_redacted_message() -> RedactedMessage:
    return RedactedMessage(
        subject="Commande 42 jamais reçue",
        body="Bonjour, écrivez-moi à [EMAIL_1]",
        replacements=(
            Replacement(placeholder="[EMAIL_1]", original_value="jean@example.com"),
        ),
    )


def a_received_ticket() -> Ticket:
    return Ticket.receive(
        ticket_id=TicketId(uuid4()),
        submission=a_submission(),
        redacted_message=a_redacted_message(),
        received_at=RECEIVED_AT,
    )


def test_a_received_ticket_starts_in_received_status() -> None:
    ticket = a_received_ticket()

    assert ticket.status is TicketStatus.RECEIVED


def test_a_received_ticket_starts_at_version_one() -> None:
    ticket = a_received_ticket()

    assert ticket.version == 1


def test_receiving_a_ticket_records_ticket_received() -> None:
    ticket_id = TicketId(uuid4())
    submission = a_submission()

    ticket = Ticket.receive(ticket_id, submission, a_redacted_message(), RECEIVED_AT)

    assert ticket.collect_events() == [
        TicketReceived(
            ticket_id=ticket_id,
            tenant_id=submission.tenant_id,
            channel=Channel.EMAIL,
            redacted_message=a_redacted_message(),
            received_at=RECEIVED_AT,
        )
    ]


def test_ticket_received_carries_only_the_redacted_message() -> None:
    ticket = a_received_ticket()

    [ticket_received] = ticket.collect_events()

    assert "jean@example.com" not in ticket_received.redacted_message.body


def test_collecting_events_empties_the_recorded_events() -> None:
    ticket = a_received_ticket()

    ticket.collect_events()

    assert ticket.collect_events() == []
