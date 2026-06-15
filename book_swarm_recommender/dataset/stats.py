from __future__ import annotations
from collections import Counter, defaultdict
from statistics import mean
from typing import Dict
from ..data_loader import DataRepository

class DatasetProfiler:
    def __init__(self, repo: DataRepository):
        self.repo = repo

    def summarize(self) -> Dict:
        review_by_user = Counter(r.user_id for r in self.repo.reviews)
        review_by_item = Counter(r.book_id for r in self.repo.reviews)
        ratings = [r.rating for r in self.repo.reviews]
        categories = Counter(c for b in self.repo.all_books() for c in b.categories)
        return {
            "num_users": len(self.repo.users),
            "num_books": len(self.repo.books),
            "num_reviews": len(self.repo.reviews),
            "density": round(len(self.repo.reviews) / max(len(self.repo.users) * len(self.repo.books), 1), 6),
            "avg_reviews_per_user": round(mean(review_by_user.values()), 3) if review_by_user else 0,
            "avg_reviews_per_book": round(mean(review_by_item.values()), 3) if review_by_item else 0,
            "avg_rating": round(mean(ratings), 3) if ratings else 0,
            "category_distribution": dict(categories.most_common()),
        }
