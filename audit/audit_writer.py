import json
from audit.models import AuditRecord


class AuditWriter:
    """
    Audit writer (v1: JSON Lines)
    """

    def __init__(self, path: str = "audit.json"):
        """
        初始化审计写入器
        """
        self.path = path

    def write(self, record: dict):
        """
        写入审计日志
        """
        # 将 AuditRecord 对象转换为字典
        record_dict = record.to_dict()

        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record_dict, ensure_ascii=False) + "\n")
