from collections.abc import Callable
from dataclasses import dataclass

from triage.qualification.domain.answers import Answer
from triage.qualification.domain.triage_decision import TriageDecision
from triage.shared_kernel.identifiers import TenantId

type Condition = Callable[[tuple[Answer, ...]], bool]


@dataclass(frozen=True, slots=True)
class Rule:
    name: str
    condition: Condition
    triage_decision: TriageDecision


@dataclass(frozen=True, slots=True)
class Policy:
    tenant_id: TenantId
    version: int
    rules: tuple[Rule, ...]
