from __future__ import annotations
from statistics import mean
from typing import Dict, Iterable, List, Sequence, Set
from ..engine import BookRecommendationEngine
from .metrics import precision_at_k, recall_at_k, ndcg_at_k

class OfflineEvaluator:
    def __init__(self, engine: BookRecommendationEngine):
        self.engine = engine

    def evaluate_cases(self, cases: List[Dict], k: int = 10) -> Dict:
        rows = []
        for case in cases:
            response = self.engine.recommend(case["user_id"], case["query"], top_k=k)
            rec_ids = [item.book.id for item in response.recommendations]
            relevant = set(map(str, case.get("relevant_book_ids", [])))
            rows.append({
                "user_id": case["user_id"],
                "precision": precision_at_k(rec_ids, relevant, k),
                "recall": recall_at_k(rec_ids, relevant, k),
                "ndcg": ndcg_at_k(rec_ids, relevant, k),
                "hit": 1.0 if any(x in relevant for x in rec_ids[:k]) else 0.0,
            })
        return {
            "k": k,
            "num_cases": len(rows),
            "precision_at_k": round(mean([r["precision"] for r in rows]), 4) if rows else 0.0,
            "recall_at_k": round(mean([r["recall"] for r in rows]), 4) if rows else 0.0,
            "ndcg_at_k": round(mean([r["ndcg"] for r in rows]), 4) if rows else 0.0,
            "hit_rate_at_k": round(mean([r["hit"] for r in rows]), 4) if rows else 0.0,
            "rows": rows,
        }
