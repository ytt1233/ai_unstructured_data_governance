import uuid
from datetime import datetime
from core.models import StageResult, RuleResult
from audit.models import AuditRecord

def build_audit_record(document: dict, decision_result) -> dict:
    #构建审计记录
    stages = []
    for stage in decision_result.stage_results:
        rule_results = []
        for r in stage.rule_results:
            rule_results.append(
                RuleResult(
                    rule_id=r.rule_id,
                    rule_type=r.rule_type,
                    severity=r.severity,
                    passed=r.passed,
                    message=r.message,
                    details=r.details
                )
            )
        
        stages.append(
            StageResult(
                stage_name=stage.stage_name,
                passed=stage.passed,
                rule_results=rule_results,
                interrupted=stage.interrupted
            )
        )
    
    # 创建 AuditRecord 对象
    record = AuditRecord(
        document_id=document.get("document_id"),
        file_name=document.get("file_name"),
        file_type=document.get("file_type"),
        decision=decision_result.decision.value,
        stages=stages,
        reject_reasons=decision_result.reject_reasons,
        warning_reasons=decision_result.warning_reasons
    )
    
    return record
    # return {
    #     "audit_id": str(uuid.uuid4()),
    #     "document_id": document.get("document_id"),
    #     "file_name": document.get("file_name"),
    #     "file_type": document.get("file_type"),

    #     "decision": decision_result.decision.value,
    #     "decision_time": datetime.utcnow().isoformat(),

    #     "stages": [
    #         {
    #             "stage_name": stage.stage_name,
    #             "passed": stage.passed,
    #             "rules": [
    #                 {
    #                     "rule_id": r.rule_id,
    #                     "rule_type": r.rule_type,
    #                     "severity": r.severity,
    #                     "passed": r.passed,
    #                     "message": r.message,
    #                     "details": r.details,
    #                 }
    #                 for r in stage.rule_results
    #             ],
    #         }
    #         for stage in decision_result.stage_results
    #     ],

    #     "reject_reasons": decision_result.reject_reasons,
    #     "warning_reasons": decision_result.warning_reasons,

    #     "engine_version": "v0.1",
    #     "ruleset_version": "v1",
    # }
