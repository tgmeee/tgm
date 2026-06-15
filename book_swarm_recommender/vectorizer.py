from __future__ import annotations
import math
from collections import Counter
from typing import Dict, Iterable, List
from .text_processing import tokenize

SparseVector = Dict[str, float]

class SimpleTfidfVectorizer:
    """Small dependency-free TF-IDF vectorizer for course project reproducibility."""
    def __init__(self, min_df: int = 1):
        self.min_df = min_df
        self.idf: Dict[str, float] = {}
        self.vocabulary_: List[str] = []

    def fit(self, documents: Iterable[str]) -> "SimpleTfidfVectorizer":
        docs = [tokenize(doc) for doc in documents]
        df = Counter()
        for tokens in docs:
            df.update(set(tokens))
        n_docs = max(len(docs), 1)
        vocab = sorted(t for t, c in df.items() if c >= self.min_df)
        self.vocabulary_ = vocab
        self.idf = {t: math.log((1 + n_docs) / (1 + df[t])) + 1 for t in vocab}
        return self

    def transform_one(self, document: str) -> SparseVector:
        tokens = tokenize(document)
        tf = Counter(t for t in tokens if t in self.idf)
        if not tf:
            return {}
        max_tf = max(tf.values())
        vec = {t: (c / max_tf) * self.idf[t] for t, c in tf.items()}
        return normalize(vec)

def dot(a: SparseVector, b: SparseVector) -> float:
    if len(a) > len(b):
        a, b = b, a
    return sum(v * b.get(k, 0.0) for k, v in a.items())

def norm(a: SparseVector) -> float:
    return math.sqrt(sum(v * v for v in a.values()))

def normalize(a: SparseVector) -> SparseVector:
    n = norm(a)
    if n == 0:
        return {}
    return {k: v / n for k, v in a.items()}

def cosine(a: SparseVector, b: SparseVector) -> float:
    if not a or not b:
        return 0.0
    return dot(a, b)

def minmax_normalize(scores: Dict[str, float]) -> Dict[str, float]:
    if not scores:
        return {}
    vals = list(scores.values())
    lo, hi = min(vals), max(vals)
    if hi == lo:
        return {k: 1.0 for k in scores}
    return {k: (v - lo) / (hi - lo) for k, v in scores.items()}
