from datetime import datetime
from typing import Self

from triage.qualification.domain.answers import Answer
from triage.qualification.domain.errors import QualificationAlreadyDecided
from triage.qualification.domain.events import QualificationDecided
from triage.qualification.domain.policy import AppliedRule
from triage.qualification.domain.qualification_status import QualificationStatus
from triage.qualification.domain.redacted_message import RedactedMessage
from triage.qualification.domain.usd_amount import UsdAmount
from triage.shared_kernel.identifiers import TenantId, TicketId


class Qualification:
    def __init__(
        self,
        ticket_id: TicketId,
        tenant_id: TenantId,
        redacted_message: RedactedMessage,
    ) -> None:
        self._ticket_id = ticket_id
        self._tenant_id = tenant_id
        self._redacted_message = redacted_message
        self._answers: tuple[Answer, ...] = ()
        self._cost: UsdAmount | None = None
        self._applied_rule: AppliedRule | None = None
        self._decided_at: datetime | None = None
        self._status = QualificationStatus.STARTED
        self._version = 1
        self._recorded_events: list[QualificationDecided] = []

    @classmethod
    def start(
        cls,
        ticket_id: TicketId,
        tenant_id: TenantId,
        redacted_message: RedactedMessage,
    ) -> Self:
        return cls(ticket_id, tenant_id, redacted_message)

    @property
    def ticket_id(self) -> TicketId:
        return self._ticket_id

    @property
    def status(self) -> QualificationStatus:
        return self._status

    @property
    def version(self) -> int:
        return self._version

    def collect_events(self) -> list[QualificationDecided]:
        events = self._recorded_events
        self._recorded_events = []
        return events

    def decide(
        self,
        answers: tuple[Answer, ...],
        cost: UsdAmount,
        applied_rule: AppliedRule,
        decided_at: datetime,
    ) -> None:
        self._ensure_qualification_is_not_decided_yet()
        self._answers = answers
        self._cost = cost
        self._applied_rule = applied_rule
        self._decided_at = decided_at
        self._transition_to(QualificationStatus.DECIDED)
        self._record_event(
            QualificationDecided(
                ticket_id=self._ticket_id,
                tenant_id=self._tenant_id,
                redacted_message=self._redacted_message,
                answers=answers,
                cost=cost,
                applied_rule=applied_rule,
                decided_at=decided_at,
            )
        )

    def _ensure_qualification_is_not_decided_yet(self) -> None:
        if self._status is QualificationStatus.DECIDED:
            raise QualificationAlreadyDecided(self._ticket_id)

    def _transition_to(self, next_status: QualificationStatus) -> None:
        self._status = next_status
        self._version += 1

    def _record_event(self, event: QualificationDecided) -> None:
        self._recorded_events.append(event)
