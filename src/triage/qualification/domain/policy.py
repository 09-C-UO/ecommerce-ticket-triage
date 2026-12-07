from collections.abc import Callable
from dataclasses import dataclass

from triage.qualification.domain.answers import Answer
from triage.qualification.domain.errors import NoRuleMatched
from triage.qualification.domain.triage_decision import TriageDecision
from triage.shared_kernel.identifiers import TenantId

type Condition = Callable[[tuple[Answer, ...]], bool]


@dataclass(frozen=True, slots=True)
class Rule:
    name: str
    condition: Condition
    triage_decision: TriageDecision


@dataclass(frozen=True, slots=True)
class AppliedRule:
    rule_name: str
    triage_decision: TriageDecision
    policy_version: int


@dataclass(frozen=True, slots=True)
class Policy:
    tenant_id: TenantId
    version: int
    rules: tuple[Rule, ...]

    def apply(self, answers: tuple[Answer, ...]) -> AppliedRule:
        for rule in self.rules:
            if rule.condition(answers):
                return AppliedRule(
                    rule_name=rule.name,
                    triage_decision=rule.triage_decision,
                    policy_version=self.version,
                )
        raise NoRuleMatched(self.tenant_id, self.version)
