from .enums import Severity, Decision
from .models import StageResult, DecisionResult

def make_decision(document_id, StageResults: list[StageResult]) -> DecisionResult:
    """Make a decision based on the stage result

    Args:
        document_id (str): The document id
        stage_result (StageResult): The result of the stage 

    Returns:
        DecisionResult: The decision result
    """
    reject_reasons = []
    warning_reasons = []

    for stage in StageResults:
        for r in stage.rule_results:

            if r.severity == Severity.REJECT.value and r.passed == False:
                reject_reasons.append(r.message)
            if r.severity == Severity.WARNING.value and r.passed == False:
                warning_reasons.append(r.message)

    if reject_reasons:
        decision = Decision.REJECT
    elif warning_reasons:
        decision = Decision.ACCEPT_WITH_WARNING
    else:
        decision = Decision.ACCEPT

    return DecisionResult(
        document_id=document_id,
        decision=decision,
        stage_results=StageResults,
        reject_reasons=reject_reasons,
        warning_reasons=warning_reasons
    )
