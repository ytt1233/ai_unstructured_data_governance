from dataclasses import dataclass
from typing import Dict, Any, Optional, List
from .enums import *

@dataclass  
class RuleResult:
    rule_id: str
    rule_type: str
    severity : str
    passed: bool
    message: str
    details: Optional[Dict[str, Any]] = None,
    

@dataclass
class StageResult:
    stage_name: str
    passed: bool
    rule_results: List[RuleResult]
    interrupted: bool

@dataclass
class DecisionResult:
    document_id: str
    decision: Decision
    stage_results: List[StageResult]
    reject_reasons: List[str]
    warning_reasons: List[str]
