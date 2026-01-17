
from dataclasses import dataclass, asdict, field
from typing import List, Dict, Any, Optional
from core.enums import Decision
import uuid
from datetime import datetime
from core.models import StageResult


@dataclass
class AuditRecord:
    # document_id: str
    # decision: Decision
    # timestamp: str
    # stage_results: List[Dict[str, Any]]
    # reject_reasons: List[str] 
    # warning_reasons: List[str]
    audit_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    document_id: Optional[str] = None
    file_name: Optional[str] = None
    file_type: Optional[str] = None
    decision: Optional[str] = None
    decision_time: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    stages: List[StageResult] = field(default_factory=list)
    reject_reasons: List[str] = field(default_factory=list)
    warning_reasons: List[str] = field(default_factory=list)
    engine_version: str = "v0.1"
    ruleset_version: str = "v1"

    def to_dict(self):
        """转换为字典"""
        return asdict(self)