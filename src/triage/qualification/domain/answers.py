from dataclasses import dataclass


@dataclass(frozen=True, slots=True, order=True)
class CascadeLevel:
    value: int


@dataclass(frozen=True, slots=True)
class PredicateAnswer:
    name: str
    probability: float
    confidence: float
    level: CascadeLevel
    provider: str


@dataclass(frozen=True, slots=True)
class ChoiceAnswer:
    name: str
    choice: str
    confidence: float
    level: CascadeLevel
    provider: str


@dataclass(frozen=True, slots=True)
class ScoreAnswer:
    name: str
    score: float
    confidence: float
    level: CascadeLevel
    provider: str


type Answer = PredicateAnswer | ChoiceAnswer | ScoreAnswer
