from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Optional

DIFFICULTY_ORDER = {"beginner": 1, "intermediate": 2, "advanced": 3}

@dataclass(frozen=True)
class Book:
    id: str
    title: str
    authors: List[str]
    year: int
    publisher: str
    categories: List[str]
    tags: List[str]
    difficulty: str
    rating: float
    popularity: float
    review_count: int
    summary: str

    @classmethod
    def from_dict(cls, data: Dict) -> "Book":
        return cls(
            id=str(data["id"]),
            title=str(data["title"]),
            authors=list(data.get("authors", [])),
            year=int(data.get("year", 0) or 0),
            publisher=str(data.get("publisher", "")),
            categories=list(data.get("categories", [])),
            tags=list(data.get("tags", [])),
            difficulty=str(data.get("difficulty", "intermediate")),
            rating=float(data.get("rating", 0.0)),
            popularity=float(data.get("popularity", 0.0)),
            review_count=int(data.get("review_count", 0)),
            summary=str(data.get("summary", "")),
        )

    def document(self) -> str:
        fields = [
            self.title,
            " ".join(self.authors),
            self.publisher,
            " ".join(self.categories),
            " ".join(self.tags),
            self.difficulty,
            self.summary,
        ]
        return " ".join(fields)

@dataclass(frozen=True)
class UserProfile:
    id: str
    name: str
    age: int
    location: str
    interests: List[str]
    preferred_difficulty: str
    liked_books: List[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Dict) -> "UserProfile":
        return cls(
            id=str(data["id"]),
            name=str(data.get("name", data["id"])),
            age=int(data.get("age", 0) or 0),
            location=str(data.get("location", "unknown")),
            interests=list(data.get("interests", [])),
            preferred_difficulty=str(data.get("preferred_difficulty", "intermediate")),
            liked_books=[str(x) for x in data.get("liked_books", [])],
        )

@dataclass(frozen=True)
class Review:
    user_id: str
    book_id: str
    rating: float
    timestamp: str = ""
    review_text: str = ""

@dataclass
class QueryIntent:
    raw_query: str
    intent: str
    keywords: List[str]
    categories: List[str]
    difficulty: Optional[str]
    need_path: bool = False

@dataclass
class RecommendationItem:
    book: Book
    score: float
    content_score: float
    collaborative_score: float
    profile_score: float
    difficulty_score: float
    popularity_score: float
    diversity_penalty: float = 0.0
    reasons: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return {
            "book_id": self.book.id,
            "title": self.book.title,
            "score": round(self.score, 4),
            "content_score": round(self.content_score, 4),
            "collaborative_score": round(self.collaborative_score, 4),
            "profile_score": round(self.profile_score, 4),
            "difficulty_score": round(self.difficulty_score, 4),
            "popularity_score": round(self.popularity_score, 4),
            "diversity_penalty": round(self.diversity_penalty, 4),
            "difficulty": self.book.difficulty,
            "categories": self.book.categories,
            "reasons": self.reasons,
        }

@dataclass
class AgentTraceStep:
    agent: str
    action: str
    detail: str

@dataclass
class RecommendationResponse:
    user_id: str
    query: str
    intent: QueryIntent
    recommendations: List[RecommendationItem]
    study_path: List[str]
    trace: List[AgentTraceStep]

    def to_dict(self) -> Dict:
        return {
            "user_id": self.user_id,
            "query": self.query,
            "intent": self.intent.__dict__,
            "recommendations": [item.to_dict() for item in self.recommendations],
            "study_path": list(self.study_path),
            "trace": [step.__dict__ for step in self.trace],
        }
