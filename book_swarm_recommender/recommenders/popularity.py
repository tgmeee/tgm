from __future__ import annotations
from typing import Dict, Iterable
from ..schema import Book
from ..vectorizer import minmax_normalize

class PopularityRecommender:
    """Bayesian-like popularity and rating baseline."""
    def __init__(self, books: Iterable[Book]):
        self.books = list(books)
        raw = {b.id: 0.65 * b.rating / 5.0 + 0.35 * b.popularity for b in self.books}
        self.scores = minmax_normalize(raw)

    def score(self) -> Dict[str, float]:
        return dict(self.scores)
