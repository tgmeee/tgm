from __future__ import annotations
import json
from pathlib import Path
from typing import Iterable, List
from .schema import RecommendationResponse

class JsonlHistoryStore:
    """Append-only recommendation history for audit and reproducibility."""
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def append(self, response: RecommendationResponse) -> None:
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(response.to_dict(), ensure_ascii=False) + "\n")

    def read_all(self) -> List[dict]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines() if line.strip()]
