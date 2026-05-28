from dataclasses import dataclass, field
from typing import List, Dict, Any
from metadata import Metadata

@dataclass
class Block:
    block_id: str
    text: str
    block_type: str   # paragraph/table/header/footer
    page_num: int
    bbox: tuple | None = None

@dataclass
class Page:
    page_num: int
    blocks: List[Block] = field(default_factory=list)

@dataclass
class Document:
    doc_id: str
    file_name: str
    file_type: str
    file_path: str

    raw_text: str = ""
    cleaned_text: str = ""

    pages: List[Page] = field(default_factory=list)

    metadata: Metadata = field(default_factory=Metadata)

    audit_trail: List[Any] = field(default_factory=list)