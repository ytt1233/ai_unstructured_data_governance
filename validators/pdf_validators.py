from .base import BaseValidator
from typing import Dict, Any

class PDFHeaderValidator(BaseValidator):
    """
    检验PDF文件是否包含合法的PDF文件头（%PDF-）
    """
    def _validate(self, document: Dict[str, Any]) :
        """
        文件头校验逻辑
        """
        file_path = document["file_path"]
        file_type = document["file_type"]
        #1、非PDF文件跳过校验，不适用本规则
        if file_type != "pdf":
            return True, "Not a PDF file, skip PDF header check.", {}
        if not file_path:
            return False, "Missing file path for PDF header validation.", {}
        try:
            with open(file_path, "rb") as f:
                header = f.read(8)  # %PDF-1.x 一般在前 8 字节内
        except Exception as e:
            return False, f"Failed to read PDF file header.", {"error": str(e)}
        #2、判断文件头
        if header.startswith(b'%PDF-'):
            return True, "PDF header is valid.", {"header": header.decode(errors="ignore")}
        return False, "Invalid PDF header: missing %PDF- signature.", {"header": header.decode(errors="ignore")}
    

class PDFEOFValidator(BaseValidator):
    """
    检验PDF文件是否包含合法的EOF标识(%%EOF）
    """
    def _validate(self, document: Dict[str, Any]) :
        """
        EOF校验逻辑
        """
        file_path = document["file_path"]
        file_type = document["file_type"]
        #1、非PDF文件跳过校验，不适用本规则
        if file_type != "pdf":
            return True, "Not a PDF file, skip PDF EOF check.", {}
        if not file_path:
            return False, "Missing file path for PDF EOF validation.", {}
        try:
            with open(file_path, "rb") as f:
                f.seek(-1024, 2) #移动指针，从文件尾向前读1024个字节
                tail = f.read()  
        except OSError:
            #文件可能小于1024字节，那么从头读取
            try:
                with open(file_path, "rb"):
                    tail = f.read()
            except Exception as e:
                return False, "Failed to read PDF file for EOF check.", {"error": str(e)}

        #2、检查EOF标识
        if b'%%EOF' in tail:
            return True, "Valid PDF EOF marker detected.", {}
        return False, "Invalid PDF file: missing %%EOF marker.", {"tail_preview": tail[-50:].decode(errors="ignore")}
        

