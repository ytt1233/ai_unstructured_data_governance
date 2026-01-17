from .base import BaseValidator
from typing import Dict, Any


class DocumentUsageValidator(BaseValidator):
    """
    检查文档是否具备基本可用性（V1）：
    - 是否存在可用文本
    - 文本长度是否达到最小阈值
    """
    def _validate(self, document: Dict[str, Any]) -> None:
        text = document.get("text")
        if not text or not isinstance(text, str):
            return False, "Document has no extracted text", {"text_present": False}
        text_length = len(text)
        min_text_length = self.config.get("min_text_length", 1000)
        if text_length < min_text_length:
            return False, f"Document text too short ({text_length} < {min_text_length})", {"text_length": text_length,"min_required": min_text_length}
        return True, "Document usability check passed", {"text_length": text_length}