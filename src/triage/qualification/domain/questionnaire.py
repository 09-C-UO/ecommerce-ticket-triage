from dataclasses import dataclass

from triage.qualification.domain.errors import QuestionNameIsNotUnique


@dataclass(frozen=True, slots=True)
class PredicateQuestion:
    name: str
    instructions: str


@dataclass(frozen=True, slots=True)
class ChoiceQuestion:
    name: str
    instructions: str
    choices: tuple[str, ...]


type Question = PredicateQuestion | ChoiceQuestion


@dataclass(frozen=True, slots=True)
class Questionnaire:
    questions: tuple[Question, ...]

    def __post_init__(self) -> None:
        self._ensure_every_question_name_is_unique()

    def _ensure_every_question_name_is_unique(self) -> None:
        # Rules read an answer by its name alone, whatever its type (ADR 0020).
        seen_names: set[str] = set()
        for question in self.questions:
            if question.name in seen_names:
                raise QuestionNameIsNotUnique(question.name)
            seen_names.add(question.name)
