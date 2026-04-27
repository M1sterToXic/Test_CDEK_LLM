from dataclasses import dataclass
from pathlib import Path


@dataclass
class KnowledgeDoc:
    source: str
    text: str
    category: str
    country: str | None


FILE_MAP = {
    "general_info.txt": {"category": "general", "country": None},
    "deadlines.txt": {"category": "deadlines", "country": None},
    "benefits.txt": {"category": "benefits", "country": None},
    "germany_rules.txt": {"category": "country", "country": "germany"},
    "france_rules.txt": {"category": "country", "country": "france"},
}


def load_knowledge_base(data_dir: Path) -> list[KnowledgeDoc]:
    docs: list[KnowledgeDoc] = []
    for filename, meta in FILE_MAP.items():
        file_path = data_dir / filename
        text = file_path.read_text(encoding="utf-8").strip()
        docs.append(
            KnowledgeDoc(
                source=filename,
                text=text,
                category=meta["category"],
                country=meta["country"],
            )
        )
    return docs
