from datetime import datetime
from typing import Self

from triage.shared_kernel.identifiers import TenantId, TicketId
from triage.ticketing.domain.events import (
    TicketEscalated,
    TicketEvent,
    TicketQualified,
    TicketReceived,
)
from triage.ticketing.domain.submission import (
    IdempotencyKey,
    RedactedMessage,
    Submission,
)
from triage.ticketing.domain.ticket_status import TicketStatus
from triage.ticketing.domain.triage_decision import TriageDecision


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
        self._recorded_events: list[TicketEvent] = []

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
    def idempotency_key(self) -> IdempotencyKey:
        return self._submission.idempotency_key

    @property
    def status(self) -> TicketStatus:
        return self._status

    @property
    def version(self) -> int:
        return self._version

    def collect_events(self) -> list[TicketEvent]:
        events = self._recorded_events
        self._recorded_events = []
        return events

    def record_qualification(self, triage_decision: TriageDecision) -> None:
        if self._qualification_arrives_too_late():
            return
        if triage_decision is TriageDecision.ESCALATE:
            self._escalate()
        else:
            self._qualify()

    def _qualification_arrives_too_late(self) -> bool:
        return self._status is not TicketStatus.RECEIVED

    def _qualify(self) -> None:
        self._transition_to(TicketStatus.QUALIFIED)
        self._record_event(TicketQualified(ticket_id=self._id))

    def _escalate(self) -> None:
        self._transition_to(TicketStatus.ESCALATED)
        self._record_event(TicketEscalated(ticket_id=self._id))

    def _transition_to(self, next_status: TicketStatus) -> None:
        self._status = next_status
        self._version += 1

    def _record_event(self, event: TicketEvent) -> None:
        self._recorded_events.append(event)
