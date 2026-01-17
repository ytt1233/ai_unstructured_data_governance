import os
from .base import BaseValidator
from typing import Dict, Any

class FileExtensionValidator(BaseValidator):
    """
    检验文件扩展名是否合法
    """
    def _validate(self, document: Dict[str, Any]) :
        """
        文件扩展名校验逻辑
        """
        file_name = document.get("file_name","")
        allowed_extensions = self.config.get("allowed_extensions", [])

        #取文件扩展名
        _,file_extensions = os.path.splitext(file_name)
        file_extensions = file_extensions.lower()

        if file_extensions in allowed_extensions:
            return True,f"File extension '{file_extensions}' is allowed.",{}    
        return False,f"File extension '{file_extensions}' is not allowed.",{"file_name": file_name,"detected_extension": file_extensions,"allowed_extensions": allowed_extensions,}
        
