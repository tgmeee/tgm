from __future__ import annotations
import csv
import json
from pathlib import Path
from typing import Dict, Iterable, List
from .schema import Book, Review, UserProfile

class DataRepository:
    """Centralized data access layer for books, users, review records, and evaluation cases."""
    def __init__(self, data_dir: str | Path):
        self.data_dir = Path(data_dir)
        self.books = self._load_books()
        self.users = self._load_users()
        self.reviews = self._load_reviews()

    def _load_books(self) -> Dict[str, Book]:
        raw = json.loads((self.data_dir / "books.json").read_text(encoding="utf-8"))
        return {str(item["id"]): Book.from_dict(item) for item in raw}

    def _load_users(self) -> Dict[str, UserProfile]:
        raw = json.loads((self.data_dir / "users.json").read_text(encoding="utf-8"))
        return {str(item["id"]): UserProfile.from_dict(item) for item in raw}

    def _load_reviews(self) -> List[Review]:
        path = self.data_dir / "reviews.csv"
        if not path.exists():
            path = self.data_dir / "ratings.csv"
        rows: List[Review] = []
        with path.open("r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                rows.append(Review(
                    user_id=str(row["user_id"]),
                    book_id=str(row["book_id"]),
                    rating=float(row["rating"]),
                    timestamp=str(row.get("timestamp", "")),
                    review_text=str(row.get("review_text", "")),
                ))
        return rows

    @property
    def ratings(self):
        return [(r.user_id, r.book_id, r.rating) for r in self.reviews]

    def get_book(self, book_id: str) -> Book:
        return self.books[str(book_id)]

    def get_user(self, user_id: str) -> UserProfile:
        return self.users[str(user_id)]

    def all_books(self) -> List[Book]:
        return list(self.books.values())

    def all_users(self) -> List[UserProfile]:
        return list(self.users.values())

    def user_history(self, user_id: str) -> Dict[str, float]:
        result: Dict[str, float] = {}
        for r in self.reviews:
            if r.user_id == str(user_id):
                result[r.book_id] = r.rating
        return result

    def load_eval_cases(self) -> List[Dict]:
        path = self.data_dir / "eval_cases.json"
        if not path.exists():
            return []
        return json.loads(path.read_text(encoding="utf-8"))

    def dataset_info(self) -> Dict:
        path = self.data_dir / "dataset_info.json"
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
