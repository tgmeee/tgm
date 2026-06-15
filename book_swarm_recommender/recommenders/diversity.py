from __future__ import annotations
from typing import Iterable, List, Tuple
from ..schema import RecommendationItem
from ..text_processing import keyword_overlap

class MMRDiversityReranker:
    """Maximal Marginal Relevance reranking to avoid one-topic recommendation lists."""
    def __init__(self, lambda_relevance: float = 0.78):
        self.lambda_relevance = lambda_relevance

    def rerank(self, items: List[RecommendationItem], top_k: int) -> List[RecommendationItem]:
        selected: List[RecommendationItem] = []
        candidates = list(items)
        while candidates and len(selected) < top_k:
            best_idx = 0
            best_value = float('-inf')
            for idx, item in enumerate(candidates):
                novelty_penalty = 0.0
                item_terms = item.book.tags + item.book.categories
                if selected:
                    novelty_penalty = max(keyword_overlap(item_terms, s.book.tags + s.book.categories) for s in selected)
                mmr = self.lambda_relevance * item.score - (1 - self.lambda_relevance) * novelty_penalty
                if mmr > best_value:
                    best_value = mmr
                    best_idx = idx
                    item.diversity_penalty = novelty_penalty
            selected.append(candidates.pop(best_idx))
        return selected
