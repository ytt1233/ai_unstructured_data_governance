import re
from .base import BaseValidator

PHONE_PATTERN = re.compile(r'1[3-9]\d{9}')
EMAIL_PATTERN = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
ID_CARD_PATTERN = re.compile(r'\b\d{17}[\dXx]\b')


class PiiRemainingValidator(BaseValidator):
    """ 
    v1：校验手机号、邮箱、身份证号是否已经脱敏
    """
    def _validate(self, document: dict):
        text = document.get("text")

        if not text or not isinstance(text, str):
            return False, "Document text not available for PII check", {}

        found = {
            "phone": PHONE_PATTERN.findall(text),
            "email": EMAIL_PATTERN.findall(text),
            "id_card": ID_CARD_PATTERN.findall(text),
        }

        # 过滤空结果
        found = {k: v for k, v in found.items() if v}

        if found:
            return (
                False,
                "PII detected in document text",
                {
                    "pii_types": list(found.keys()),
                    "counts": {k: len(v) for k, v in found.items()}
                }
            )

        return True, "No PII detected", {}

    