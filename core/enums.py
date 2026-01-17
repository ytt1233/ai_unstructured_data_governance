from enum import Enum 

class Severity(Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    REJECT = "REJECT"

class Decision(Enum):
    ACCEPT = "ACCEPT"
    ACCEPT_WITH_WARNING = "ACCEPT_WITH_WARNING"
    REJECT = "REJECT"

