import pytest

from triage.qualification.domain.errors import QuestionNameIsNotUnique
from triage.qualification.domain.questionnaire import (
    ChoiceQuestion,
    PredicateQuestion,
    Questionnaire,
)


def test_a_questionnaire_keeps_its_questions_in_order() -> None:
    vip = PredicateQuestion(name="vip", instructions="Is the customer a VIP?")
    category = ChoiceQuestion(
        name="category",
        instructions="What is the request about?",
        choices=("other", "order_status"),
    )

    questionnaire = Questionnaire(questions=(vip, category))

    assert questionnaire.questions == (vip, category)


def test_two_questions_of_different_types_cannot_share_a_name() -> None:
    with pytest.raises(QuestionNameIsNotUnique):
        Questionnaire(
            questions=(
                PredicateQuestion(name="vip", instructions="Is the customer a VIP?"),
                ChoiceQuestion(
                    name="vip",
                    instructions="Which VIP tier?",
                    choices=("gold", "silver"),
                ),
            )
        )
