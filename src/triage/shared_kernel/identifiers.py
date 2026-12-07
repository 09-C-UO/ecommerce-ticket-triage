from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class TicketId:
    value: UUID


@dataclass(frozen=True, slots=True)
class TenantId:
    value: UUID
