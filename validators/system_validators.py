from validators.base import BaseValidator

class SupportedFileTypeValidator(BaseValidator):
    """
    系统级校验，是否允许进入系统
    """

    def _validate(self, document):  

        is_fatal = self.config.get("fatal", False)

        file_type = document.get("file_type")

        supported_types = self.config.get("supported_types", [])

        if file_type not in supported_types:
            return False, f'Unsupported file type: {file_type}', {}
        return True, "File type supported.", {}