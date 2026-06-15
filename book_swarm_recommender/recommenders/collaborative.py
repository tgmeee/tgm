from __future__ import annotations
import math
from collections import defaultdict
from typing import Dict, Iterable, List, Tuple
from ..schema import Book, UserProfile, Review
from ..vectorizer import minmax_normalize

class ItemBasedCollaborativeFilter:
    """Scalable item-item collaborative filtering from explicit ratings.

    Instead of comparing every item pair, the model builds co-rating pairs from
    users' histories, computes cosine similarity, and keeps only top-N neighbors.
    This is enough for thousands of items and tens of thousands of reviews in a
    dependency-free course project.
    """
    def __init__(self, ratings: Iterable[Tuple[str, str, float]] | Iterable[Review], books: Iterable[Book], top_neighbors: int = 80, max_user_items: int = 80):
        self.books = list(books)
        self.book_ids = [book.id for book in self.books]
        self.top_neighbors = top_neighbors
        self.max_user_items = max_user_items
        self.user_ratings: Dict[str, Dict[str, float]] = defaultdict(dict)
        self.item_norm_square: Dict[str, float] = defaultdict(float)
        for item in ratings:
            if hasattr(item, 'user_id'):
                user_id, book_id, rating = item.user_id, item.book_id, float(item.rating)
            else:
                user_id, book_id, rating = item
            if book_id not in self.book_ids:
                continue
            self.user_ratings[str(user_id)][str(book_id)] = float(rating)
            self.item_norm_square[str(book_id)] += float(rating) * float(rating)
        self.similarity = self._compute_similarity()

    def _compute_similarity(self) -> Dict[str, Dict[str, float]]:
        pair_dot: Dict[Tuple[str, str], float] = defaultdict(float)
        for ratings in self.user_ratings.values():
            # Keep the strongest signals for very active users to avoid quadratic explosion.
            items = sorted(ratings.items(), key=lambda kv: kv[1], reverse=True)[: self.max_user_items]
            for i, (a, ra) in enumerate(items):
                for b, rb in items[i+1:]:
                    if a == b:
                        continue
                    x, y = (a, b) if a < b else (b, a)
                    pair_dot[(x, y)] += ra * rb
        sim: Dict[str, Dict[str, float]] = defaultdict(dict)
        for (a, b), dot in pair_dot.items():
            denom = math.sqrt(self.item_norm_square.get(a, 0.0)) * math.sqrt(self.item_norm_square.get(b, 0.0))
            if denom <= 0:
                continue
            value = dot / denom
            if value > 0:
                sim[a][b] = value
                sim[b][a] = value
        # retain top neighbors per item
        pruned: Dict[str, Dict[str, float]] = defaultdict(dict)
        for item, neighbors in sim.items():
            for nb, val in sorted(neighbors.items(), key=lambda kv: kv[1], reverse=True)[: self.top_neighbors]:
                pruned[item][nb] = val
        return pruned

    def score(self, user: UserProfile) -> Dict[str, float]:
        user_history = dict(self.user_ratings.get(user.id, {}))
        for book_id in user.liked_books:
            user_history.setdefault(book_id, 4.5)
        if not user_history:
            return {}
        scores: Dict[str, float] = defaultdict(float)
        weights: Dict[str, float] = defaultdict(float)
        for liked_id, rating in user_history.items():
            for candidate_id, sim in self.similarity.get(liked_id, {}).items():
                if candidate_id in user_history:
                    continue
                scores[candidate_id] += sim * rating
                weights[candidate_id] += abs(sim)
        raw = {book_id: scores[book_id] / weights[book_id] for book_id in scores if weights[book_id] > 0}
        return minmax_normalize(raw)
