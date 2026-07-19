from __future__ import annotations

from .models import Budget, LeanObservation


class CompilerFeedbackPolicy:
    def should_repair(self, observation: LeanObservation, budget: Budget) -> bool:
        return (
            not observation.success
            and budget.can_generate()
            and budget.can_compile()
            and budget.generation_calls < budget.max_rounds
        )

    def action(self, observation: LeanObservation) -> dict[str, str]:
        return {
            "action": "repair",
            "reason": observation.primary_category,
            "feedback": "\n".join(
                diagnostic.message for diagnostic in observation.diagnostics
            ),
        }
