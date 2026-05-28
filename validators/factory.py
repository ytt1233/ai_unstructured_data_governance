from typing import Dict, Type, Any, List
from .base import BaseValidator
from .pdf_validators import PDFHeaderValidator, PDFEOFValidator
from .file_validators import FileExtensionValidator
from .document_validators import DocumentUsageValidator
from .content_validators import PiiRemainingValidator 
from .system_validators import SupportedFileTypeValidator 
# from .header_footer_check import HeaderRemovalRatioValidator
from .header_footer_validators import HeaderFooterRemovalRatioValidator
# from .table_structure_validators import TableStructurePreservation
from .table_validator import TableCompletenessValidator

class ValidatorFactory: 
    """
    Validator 工厂类
    根据 rule_type 创建对应的 Validator 实例
    """
    _Registry : Dict[str, Type[BaseValidator]] = {
        "supported_file_types": SupportedFileTypeValidator,
        "pdf_header": PDFHeaderValidator,
        "pdf_eof": PDFEOFValidator,
        "file_extension": FileExtensionValidator,
        "document_usability": DocumentUsageValidator,
        "pii_remaining": PiiRemainingValidator,
        "header_removal_ratio": HeaderFooterRemovalRatioValidator, 
        "footer_removal_ratio": HeaderFooterRemovalRatioValidator,
        "table_completeness": TableCompletenessValidator
        # ,
        # "FOOTER_REMOVAL_RATIO_CHECK": FooterRemovalRatioCheck,
    }

    @classmethod
    def create(cls, rule_id: str, rule_type: str, severity: str, config: Dict[str, Any]) -> BaseValidator:
        """
        创建单个Validator 实例
        """
        validator_cls = cls._Registry.get(rule_type)
        if not validator_cls:
            raise ValueError(f"No validator registered for rule_type: {rule_type}") 
        
        return validator_cls(rule_id, rule_type, severity, config)
    
    @classmethod
    def create_validators(cls, rules: List[Dict[str, Any]]) -> List[BaseValidator]:
        """
        根据 rules.yaml 中的规则列表，批量创建 Validator 实例
        """
        validators = []
        for rule in rules: 
            validator = cls.create(
                rule_id=rule["rule_id"], 
                rule_type=rule["type"], 
                severity=rule["severity"], 
                config=rule
                )
            validators.append(validator)
        return validators