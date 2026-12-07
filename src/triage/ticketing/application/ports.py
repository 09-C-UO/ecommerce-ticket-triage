from datetime import datetime
from types import TracebackType
from typing import Protocol, Self

from triage.shared_kernel.identifiers import TenantId, TicketId
from triage.ticketing.domain.submission import (
    CustomerMessage,
    IdempotencyKey,
    RedactedMessage,
)
from triage.ticketing.domain.ticket import Ticket


class TicketRepository(Protocol):
    """Stores the tickets of the ticketing context."""

    async def find_id_by_idempotency_key(
        self, tenant_id: TenantId, idempotency_key: IdempotencyKey
    ) -> TicketId | None:
        """Return the ticket already received with this key for this tenant."""
        ...

    async def add(self, ticket: Ticket) -> None:
        """Register a new ticket, saved at the next commit."""
        ...


class TicketingUnitOfWork(Protocol):
    """One transaction: ticket state and its events in the outbox, or nothing."""

    @property
    def tickets(self) -> TicketRepository: ...

    async def __aenter__(self) -> Self: ...

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Roll back everything that was not committed."""
        ...

    async def commit(self) -> None:
        """Save the tickets and write their recorded events to the outbox."""
        ...


class PersonalDataRedactor(Protocol):
    """Replaces personal data with placeholders (ADR 0012)."""

    async def redact(self, original_message: CustomerMessage) -> RedactedMessage: ...


class IdGenerator(Protocol):
    """Creates the identifiers of new tickets."""

    def new_ticket_id(self) -> TicketId: ...


class Clock(Protocol):
    """Tells the current time, always timezone-aware."""

    def now(self) -> datetime: ...
