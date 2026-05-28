from .base import BaseValidator
from typing import Dict, Any, List, Tuple, Optional

class TableCompletenessValidator(BaseValidator):
    def _validate(self, document: Dict[str, Any])-> Tuple[bool, str, Dict[str, Any]]:

        null_threshold = self.config.get("null_threshold", 0.5)
        min_rows = self.config.get("min_rows", 2)
        min_cols = self.config.get("min_cols", 2)
        pass_threshold = self.config.get("pass_threshold", 0.8)

        tables = document.get("tables", [])

        total = len(tables)
        if total == 0:
            passed = False
            message = "no tables found"
            details = {}
            return passed, message, details
        
        valid = 0

        for t in tables: 
            if t is None or t.empty:
                continue

            rows, cols = t.shape
            null_ratio = t.isnull().sum().sum() / (rows * cols)

            if (
                rows >= min_rows and
                cols >= min_cols and
                null_ratio < null_threshold
            ):
                valid += 1

        score = valid / total
        passed = score >= pass_threshold
        message = f"score={score} (threshold={pass_threshold})"
        details = {"totle_tables": total, "valid_tables": valid, "score": score, "pass_threshold": pass_threshold}
        return passed, message, details