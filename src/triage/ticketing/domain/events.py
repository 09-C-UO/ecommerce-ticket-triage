from dataclasses import dataclass
from datetime import datetime

from triage.shared_kernel.identifiers import TenantId, TicketId
from triage.ticketing.domain.submission import Channel, RedactedMessage


@dataclass(frozen=True, slots=True)
class TicketReceived:
    ticket_id: TicketId
    tenant_id: TenantId
    channel: Channel
    redacted_message: RedactedMessage
    received_at: datetime
