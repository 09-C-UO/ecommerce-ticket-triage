from datetime import datetime
from typing import Self

from triage.shared_kernel.identifiers import TenantId, TicketId
from triage.ticketing.domain.events import TicketReceived
from triage.ticketing.domain.submission import RedactedMessage, Submission
from triage.ticketing.domain.ticket_status import TicketStatus


class Ticket:
    def __init__(
        self,
        ticket_id: TicketId,
        submission: Submission,
        redacted_message: RedactedMessage,
        received_at: datetime,
    ) -> None:
        self._id = ticket_id
        self._submission = submission
        self._redacted_message = redacted_message
        self._received_at = received_at
        self._status = TicketStatus.RECEIVED
        self._version = 1
        self._recorded_events: list[TicketReceived] = []

    @classmethod
    def receive(
        cls,
        ticket_id: TicketId,
        submission: Submission,
        redacted_message: RedactedMessage,
        received_at: datetime,
    ) -> Self:
        ticket = cls(ticket_id, submission, redacted_message, received_at)
        ticket._record_event(
            TicketReceived(
                ticket_id=ticket_id,
                tenant_id=submission.tenant_id,
                channel=submission.channel,
                redacted_message=redacted_message,
                received_at=received_at,
            )
        )
        return ticket

    @property
    def id(self) -> TicketId:
        return self._id

    @property
    def tenant_id(self) -> TenantId:
        return self._submission.tenant_id

    @property
    def status(self) -> TicketStatus:
        return self._status

    @property
    def version(self) -> int:
        return self._version

    def collect_events(self) -> list[TicketReceived]:
        events = self._recorded_events
        self._recorded_events = []
        return events

    def _record_event(self, event: TicketReceived) -> None:
        self._recorded_events.append(event)
