from dataclasses import dataclass

from triage.qualification.domain.answers import Answer
from triage.qualification.domain.errors import NoRuleMatched
from triage.qualification.domain.policy import Policy
from triage.qualification.domain.triage_decision import TriageDecision


@dataclass(frozen=True, slots=True)
class AppliedRule:
    rule_name: str
    triage_decision: TriageDecision
    policy_version: int


class PolicyEvaluator:
    def evaluate(self, policy: Policy, answers: tuple[Answer, ...]) -> AppliedRule:
        for rule in policy.rules:
            if rule.condition(answers):
                return AppliedRule(
                    rule_name=rule.name,
                    triage_decision=rule.triage_decision,
                    policy_version=policy.version,
                )
        raise NoRuleMatched(policy.tenant_id, policy.version)
