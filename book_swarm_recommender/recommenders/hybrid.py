from __future__ import annotations
from typing import Dict, Iterable, List, Set
from ..schema import Book, RecommendationItem

class HybridRanker:
    """Weighted hybrid ranking: content + CF + profile + difficulty + popularity."""
    def __init__(self, books: Iterable[Book], weights: Dict[str, float] | None = None):
        self.books = list(books)
        self.book_by_id = {b.id: b for b in self.books}
        self.weights = weights or {
            "content": 0.34,
            "collaborative": 0.30,
            "profile": 0.14,
            "difficulty": 0.10,
            "popularity": 0.12,
        }

    def rank(
        self,
        content_scores: Dict[str, Dict[str, float]],
        collaborative_scores: Dict[str, float],
        popularity_scores: Dict[str, float],
        exclude_book_ids: Set[str] | None = None,
        limit: int = 200,
    ) -> List[RecommendationItem]:
        exclude_book_ids = exclude_book_ids or set()
        results: List[RecommendationItem] = []
        for book in self.books:
            if book.id in exclude_book_ids:
                continue
            c = content_scores.get(book.id, {})
            content = c.get("content_score", 0.0)
            profile = c.get("profile_score", 0.0)
            difficulty = c.get("difficulty_score", 0.0)
            cf = collaborative_scores.get(book.id, 0.0)
            pop = popularity_scores.get(book.id, 0.0)
            score = (
                self.weights["content"] * content
                + self.weights["collaborative"] * cf
                + self.weights["profile"] * profile
                + self.weights["difficulty"] * difficulty
                + self.weights["popularity"] * pop
            )
            reasons = []
            if content > 0.05:
                reasons.append("内容主题与查询关键词相似")
            if cf > 0.05:
                reasons.append("协同过滤发现相似用户/相似图书偏好")
            if profile > 0.05:
                reasons.append("与用户画像兴趣标签匹配")
            if difficulty >= 0.9:
                reasons.append("难度与用户当前水平接近")
            if pop > 0.55:
                reasons.append("评分和评论热度较高")
            results.append(RecommendationItem(book, score, content, cf, profile, difficulty, pop, 0.0, reasons))
        results.sort(key=lambda x: x.score, reverse=True)
        return results[:limit]
