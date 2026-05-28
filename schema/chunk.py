from dataclasses import dataclass, field
from typing import Dict, Any

@dataclass
class Chunk:
    chunk_id: str

    text: str

    source_doc_id: str

    page_num: int | None = None

    metadata: Dict[str, Any] = field(default_factory=dict)

    embedding: list[float] | None = None