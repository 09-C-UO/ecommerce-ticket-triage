from dataclasses import dataclass
from datetime import datetime

from triage.qualification.domain.answers import Answer
from triage.qualification.domain.policy import AppliedRule
from triage.qualification.domain.redacted_message import RedactedMessage
from triage.shared_kernel.identifiers import TenantId, TicketId


@dataclass(frozen=True, slots=True)
class QualificationDecided:
    ticket_id: TicketId
    tenant_id: TenantId
    redacted_message: RedactedMessage
    answers: tuple[Answer, ...]
    applied_rule: AppliedRule
    decided_at: datetime
