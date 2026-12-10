from decimal import Decimal
from typing import assert_never

from triage.qualification.application.ports import ProvidedAnswers
from triage.qualification.domain.answers import (
    Answer,
    CascadeLevel,
    ChoiceAnswer,
    PredicateAnswer,
)
from triage.qualification.domain.questionnaire import (
    ChoiceQuestion,
    PredicateQuestion,
    Question,
    Questionnaire,
)
from triage.qualification.domain.redacted_message import RedactedMessage
from triage.qualification.domain.usd_amount import UsdAmount
from triage.shared_kernel.identifiers import TenantId, TicketId

SIMULATED_PROVIDER = "simulated"
CHEAPEST_LEVEL = CascadeLevel(0)


class SimulatedDecisionProvider:
    """Stands in for decision-gateway until it exists: sure, harmless, free.

    Every predicate is false and every choice is the first one, so the
    default rule of a policy decides.
    """

    async def ask(
        self,
        ticket_id: TicketId,  # noqa: ARG002
        tenant_id: TenantId,  # noqa: ARG002
        redacted_message: RedactedMessage,  # noqa: ARG002
        questionnaire: Questionnaire,
    ) -> ProvidedAnswers:
        return ProvidedAnswers(
            answers=tuple(
                _simulated_answer_to(question) for question in questionnaire.questions
            ),
            cost=UsdAmount(Decimal(0)),
        )


def _simulated_answer_to(question: Question) -> Answer:
    match question:
        case PredicateQuestion(name=name):
            return PredicateAnswer(
                name=name,
                probability=0.0,
                confidence=1.0,
                level=CHEAPEST_LEVEL,
                provider=SIMULATED_PROVIDER,
            )
        case ChoiceQuestion(name=name, choices=choices):
            return ChoiceAnswer(
                name=name,
                choice=choices[0],
                confidence=1.0,
                level=CHEAPEST_LEVEL,
                provider=SIMULATED_PROVIDER,
            )
        case _ as unreachable:
            assert_never(unreachable)
