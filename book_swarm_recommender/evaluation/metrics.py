from __future__ import annotations
import math
from typing import Iterable, List, Sequence, Set

def precision_at_k(recommended: Sequence[str], relevant: Set[str], k: int) -> float:
    top = list(recommended)[:k]
    if not top:
        return 0.0
    return len([x for x in top if x in relevant]) / len(top)

def recall_at_k(recommended: Sequence[str], relevant: Set[str], k: int) -> float:
    if not relevant:
        return 0.0
    top = list(recommended)[:k]
    return len([x for x in top if x in relevant]) / len(relevant)

def ndcg_at_k(recommended: Sequence[str], relevant: Set[str], k: int) -> float:
    dcg = 0.0
    for i, item in enumerate(list(recommended)[:k], start=1):
        if item in relevant:
            dcg += 1.0 / math.log2(i + 1)
    ideal = sum(1.0 / math.log2(i + 1) for i in range(1, min(len(relevant), k) + 1))
    return dcg / ideal if ideal > 0 else 0.0
