from typing import Dict, Any
from abc import ABC, abstractmethod
from core.models import RuleResult
from core.enums import Severity

class BaseValidator(ABC):
    """
    Base class for all validators
    """
    def __init__(self, rule_id: str, rule_type: str, severit: Severity, config: Dict[str, Any]):
        self.rule_id = rule_id
        self.rule_type = rule_type
        self.severity = severit
        self.config = config
        self.is_fatal = config.get("is_fatal", False)

    def excute(self, document: Dict[str, Any]) -> RuleResult:
        """
        Execute the validator
        """ 
        try:
            passed, message, details = self._validate(document)
        except Exception as e:
            return RuleResult(
                self.rule_id, 
                self.rule_type,     
                self.severity, 
                False, 
                message=f'Validator execution failed: {str(e)}', 
                details={"exception": str(e)},
            )
        
        return RuleResult(
            self.rule_id, 
            self.rule_type, 
            self.severity, 
            passed, 
            message, 
            details
            )
    
    @abstractmethod
    def _validate(self, document: Dict[str, Any]) -> tuple[bool, str, Dict[str, Any]]:
        """
        子类实现具体的校验逻辑
        返回：
        - passed: bool, 
        - message: str, 
        - details: dict,  
        """
        pass
    

