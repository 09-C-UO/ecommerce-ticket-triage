from uuid import uuid4

from triage.qualification.domain.answers import CascadeLevel, PredicateAnswer
from triage.qualification.domain.policy import Condition, Policy, Rule
from triage.qualification.domain.triage_decision import TriageDecision
from triage.shared_kernel.identifiers import TenantId

POLICY_VERSION = 7


def a_predicate_answer(name: str = "vip", probability: float = 0.9) -> PredicateAnswer:
    return PredicateAnswer(
        name=name,
        probability=probability,
        confidence=0.95,
        level=CascadeLevel(1),
        provider="simulated",
    )


def a_rule(name: str, condition: Condition, triage_decision: TriageDecision) -> Rule:
    return Rule(name=name, condition=condition, triage_decision=triage_decision)


def a_policy(*rules: Rule) -> Policy:
    return Policy(tenant_id=TenantId(uuid4()), version=POLICY_VERSION, rules=rules)
