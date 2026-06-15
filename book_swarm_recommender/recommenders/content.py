from __future__ import annotations
from typing import Dict, Iterable
from ..schema import Book, UserProfile, DIFFICULTY_ORDER
from ..text_processing import keyword_overlap, tokenize, expand_query_terms
from ..vectorizer import SimpleTfidfVectorizer, cosine

class ContentBasedRecommender:
    """TF-IDF + cosine retrieval with profile and difficulty matching."""
    def __init__(self, books: Iterable[Book]):
        self.books = list(books)
        self.book_by_id = {book.id: book for book in self.books}
        self.vectorizer = SimpleTfidfVectorizer(min_df=1).fit(book.document() for book in self.books)
        self.book_vectors = {book.id: self.vectorizer.transform_one(book.document()) for book in self.books}

    def score(self, query: str, user: UserProfile | None = None, difficulty: str | None = None) -> Dict[str, Dict[str, float]]:
        query_doc = query + " " + " ".join(expand_query_terms(query))
        if user:
            query_doc += " " + " ".join(user.interests)
        q_vec = self.vectorizer.transform_one(query_doc)
        query_tokens = set(tokenize(query)) | set(expand_query_terms(query))
        results: Dict[str, Dict[str, float]] = {}
        for book in self.books:
            content = cosine(q_vec, self.book_vectors[book.id])
            tag_tokens = set(map(str.lower, book.tags + book.categories))
            profile = keyword_overlap(user.interests if user else [], tag_tokens) if user else 0.0
            keyword = keyword_overlap(query_tokens, tag_tokens)
            diff = self._difficulty_score(book.difficulty, difficulty or (user.preferred_difficulty if user else None))
            results[book.id] = {
                "content_score": content,
                "profile_score": max(profile, keyword),
                "difficulty_score": diff,
            }
        return results

    @staticmethod
    def _difficulty_score(book_level: str, target_level: str | None) -> float:
        if not target_level:
            return 0.5
        b = DIFFICULTY_ORDER.get(book_level, 2)
        t = DIFFICULTY_ORDER.get(target_level, 2)
        return 1.0 / (1.0 + abs(b - t))
