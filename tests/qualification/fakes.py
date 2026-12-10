from datetime import datetime
from types import TracebackType
from typing import Self

from triage.qualification.application.ports import ProvidedAnswers
from triage.qualification.domain.events import QualificationDecided
from triage.qualification.domain.policy import Policy
from triage.qualification.domain.qualification import Qualification
from triage.qualification.domain.questionnaire import Questionnaire
from triage.qualification.domain.redacted_message import RedactedMessage
from triage.shared_kernel.identifiers import TenantId, TicketId


class InMemoryQualificationRepository:
    def __init__(self) -> None:
        self.saved_qualifications: list[Qualification] = []
        self.qualifications_waiting_for_commit: list[Qualification] = []

    async def has_qualification_for(self, ticket_id: TicketId) -> bool:
        return any(
            qualification.ticket_id == ticket_id
            for qualification in self.saved_qualifications
        )

    async def add(self, qualification: Qualification) -> None:
        self.qualifications_waiting_for_commit.append(qualification)


class InMemoryPolicyRepository:
    def __init__(self) -> None:
        self.active_policies: list[Policy] = []

    async def find_active_policy_of(self, tenant_id: TenantId) -> Policy | None:
        for policy in self.active_policies:
            if policy.tenant_id == tenant_id:
                return policy
        return None


class InMemoryQualificationUnitOfWork:
    def __init__(self) -> None:
        self.qualifications = InMemoryQualificationRepository()
        self.policies = InMemoryPolicyRepository()
        self.outbox: list[QualificationDecided] = []

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.qualifications.qualifications_waiting_for_commit.clear()

    async def commit(self) -> None:
        waiting_qualifications = self.qualifications.qualifications_waiting_for_commit
        for qualification in waiting_qualifications:
            self.outbox.extend(qualification.collect_events())
        self.qualifications.saved_qualifications.extend(waiting_qualifications)
        waiting_qualifications.clear()


class StubDecisionProvider:
    def __init__(self, provided_answers: ProvidedAnswers) -> None:
        self._provided_answers = provided_answers
        self.asked_questionnaires: list[Questionnaire] = []

    async def ask(
        self,
        ticket_id: TicketId,  # noqa: ARG002
        tenant_id: TenantId,  # noqa: ARG002
        redacted_message: RedactedMessage,  # noqa: ARG002
        questionnaire: Questionnaire,
    ) -> ProvidedAnswers:
        self.asked_questionnaires.append(questionnaire)
        return self._provided_answers


class FixedClock:
    def __init__(self, now: datetime) -> None:
        self._now = now

    def now(self) -> datetime:
        return self._now
