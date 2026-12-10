import pytest

from tests.ticketing.builders import (
    RECEIVED_AT,
    a_redacted_message,
    a_redaction,
    a_submission,
)
from tests.ticketing.fakes import (
    FixedClock,
    InMemoryTicketingUnitOfWork,
    StubRedactor,
    UniqueIdGenerator,
)
from triage.ticketing.application.use_cases.receive_ticket import ReceiveTicket
from triage.ticketing.domain.events import TicketReceived

pytestmark = pytest.mark.anyio


def receive_ticket_with(unit_of_work: InMemoryTicketingUnitOfWork) -> ReceiveTicket:
    return ReceiveTicket(
        unit_of_work=unit_of_work,
        redactor=StubRedactor(a_redaction()),
        id_generator=UniqueIdGenerator(),
        clock=FixedClock(RECEIVED_AT),
    )


async def test_a_received_ticket_is_saved() -> None:
    unit_of_work = InMemoryTicketingUnitOfWork()

    ticket_id = await receive_ticket_with(unit_of_work)(a_submission())

    [saved_ticket] = unit_of_work.tickets.saved_tickets
    assert saved_ticket.id == ticket_id


async def test_receiving_a_ticket_writes_ticket_received_to_the_outbox() -> None:
    unit_of_work = InMemoryTicketingUnitOfWork()
    submission = a_submission()

    ticket_id = await receive_ticket_with(unit_of_work)(submission)

    assert unit_of_work.outbox == [
        TicketReceived(
            ticket_id=ticket_id,
            tenant_id=submission.tenant_id,
            channel=submission.channel,
            redacted_message=a_redacted_message(),
            received_at=RECEIVED_AT,
        )
    ]


async def test_a_duplicate_submission_returns_the_already_received_ticket() -> None:
    unit_of_work = InMemoryTicketingUnitOfWork()
    receive_ticket = receive_ticket_with(unit_of_work)
    submission = a_submission()
    first_ticket_id = await receive_ticket(submission)

    duplicate_ticket_id = await receive_ticket(submission)

    assert duplicate_ticket_id == first_ticket_id
    assert len(unit_of_work.tickets.saved_tickets) == 1
    assert len(unit_of_work.outbox) == 1
