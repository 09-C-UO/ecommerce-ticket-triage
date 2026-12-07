from triage.shared_kernel.identifiers import TicketId
from triage.ticketing.application.ports import (
    Clock,
    IdGenerator,
    PersonalDataRedactor,
    TicketingUnitOfWork,
)
from triage.ticketing.domain.submission import Submission
from triage.ticketing.domain.ticket import Ticket


class ReceiveTicket:
    def __init__(
        self,
        unit_of_work: TicketingUnitOfWork,
        redactor: PersonalDataRedactor,
        id_generator: IdGenerator,
        clock: Clock,
    ) -> None:
        self._unit_of_work = unit_of_work
        self._redactor = redactor
        self._id_generator = id_generator
        self._clock = clock

    async def __call__(self, submission: Submission) -> TicketId:
        async with self._unit_of_work as unit_of_work:
            already_received_ticket_id = (
                await unit_of_work.tickets.find_id_by_idempotency_key(
                    submission.tenant_id, submission.idempotency_key
                )
            )
            if already_received_ticket_id is not None:
                return already_received_ticket_id

            ticket = Ticket.receive(
                ticket_id=self._id_generator.new_ticket_id(),
                submission=submission,
                redacted_message=await self._redactor.redact(
                    submission.original_message
                ),
                received_at=self._clock.now(),
            )
            await unit_of_work.tickets.add(ticket)
            await unit_of_work.commit()
            return ticket.id
