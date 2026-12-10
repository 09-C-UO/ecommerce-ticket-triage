from datetime import datetime
from types import TracebackType
from typing import Self
from uuid import uuid4

from triage.shared_kernel.identifiers import TenantId, TicketId
from triage.ticketing.domain.events import TicketEvent
from triage.ticketing.domain.submission import (
    CustomerMessage,
    IdempotencyKey,
    Redaction,
)
from triage.ticketing.domain.ticket import Ticket


class InMemoryTicketRepository:
    def __init__(self) -> None:
        self.saved_tickets: list[Ticket] = []
        self.tickets_waiting_for_commit: list[Ticket] = []

    async def find_id_by_idempotency_key(
        self, tenant_id: TenantId, idempotency_key: IdempotencyKey
    ) -> TicketId | None:
        for ticket in self.saved_tickets:
            if (
                ticket.tenant_id == tenant_id
                and ticket.idempotency_key == idempotency_key
            ):
                return ticket.id
        return None

    async def add(self, ticket: Ticket) -> None:
        self.tickets_waiting_for_commit.append(ticket)


class InMemoryTicketingUnitOfWork:
    def __init__(self) -> None:
        self.tickets = InMemoryTicketRepository()
        self.outbox: list[TicketEvent] = []

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.tickets.tickets_waiting_for_commit.clear()

    async def commit(self) -> None:
        for ticket in self.tickets.tickets_waiting_for_commit:
            self.outbox.extend(ticket.collect_events())
        self.tickets.saved_tickets.extend(self.tickets.tickets_waiting_for_commit)
        self.tickets.tickets_waiting_for_commit.clear()


class StubRedactor:
    def __init__(self, redaction: Redaction) -> None:
        self._redaction = redaction

    async def redact(self, original_message: CustomerMessage) -> Redaction:  # noqa: ARG002
        return self._redaction


class UniqueIdGenerator:
    def new_ticket_id(self) -> TicketId:
        return TicketId(uuid4())


class FixedClock:
    def __init__(self, now: datetime) -> None:
        self._now = now

    def now(self) -> datetime:
        return self._now
