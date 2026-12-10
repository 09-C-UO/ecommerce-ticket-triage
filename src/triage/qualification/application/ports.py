from dataclasses import dataclass
from datetime import datetime
from types import TracebackType
from typing import Protocol, Self

from triage.qualification.domain.answers import Answer
from triage.qualification.domain.policy import Policy
from triage.qualification.domain.qualification import Qualification
from triage.qualification.domain.questionnaire import Questionnaire
from triage.qualification.domain.redacted_message import RedactedMessage
from triage.qualification.domain.usd_amount import UsdAmount
from triage.shared_kernel.identifiers import TenantId, TicketId


class QualificationRepository(Protocol):
    """Stores the qualifications of the qualification context."""

    async def has_qualification_for(self, ticket_id: TicketId) -> bool:
        """Tell whether this ticket already has a qualification."""
        ...

    async def add(self, qualification: Qualification) -> None:
        """Register a new qualification, saved at the next commit."""
        ...


class PolicyRepository(Protocol):
    """Reads the versioned policies of the tenants."""

    async def find_active_policy_of(self, tenant_id: TenantId) -> Policy | None:
        """Return the policy version currently active for this tenant."""
        ...


class QualificationUnitOfWork(Protocol):
    """One transaction: qualification state and its events in the outbox, or nothing."""

    @property
    def qualifications(self) -> QualificationRepository: ...

    @property
    def policies(self) -> PolicyRepository: ...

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
        """Save the qualifications and write their recorded events to the outbox."""
        ...


@dataclass(frozen=True, slots=True)
class ProvidedAnswers:
    answers: tuple[Answer, ...]
    cost: UsdAmount


class DecisionProvider(Protocol):
    """Asks the model the questions about a ticket (decision-layer.md)."""

    async def ask(
        self,
        ticket_id: TicketId,
        tenant_id: TenantId,
        redacted_message: RedactedMessage,
        questionnaire: Questionnaire,
    ) -> ProvidedAnswers:
        """Return one answer per question and the cost of the model calls."""
        ...


class Clock(Protocol):
    """Tells the current time, always timezone-aware."""

    def now(self) -> datetime: ...
