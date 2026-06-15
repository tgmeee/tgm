from __future__ import annotations
from pathlib import Path
from .data_loader import DataRepository
from .agents import LocalSwarmOrchestrator
from .recommenders.content import ContentBasedRecommender
from .recommenders.collaborative import ItemBasedCollaborativeFilter
from .recommenders.popularity import PopularityRecommender
from .recommenders.hybrid import HybridRanker
from .recommenders.diversity import MMRDiversityReranker
from .history import JsonlHistoryStore

_MODEL_CACHE = {}

class BookRecommendationEngine:
    def __init__(self, data_dir: str | Path, history_path: str | Path | None = None):
        data_dir_key = str(Path(data_dir).resolve())
        if data_dir_key not in _MODEL_CACHE:
            repo = DataRepository(data_dir)
            content = ContentBasedRecommender(repo.all_books())
            cf = ItemBasedCollaborativeFilter(repo.reviews, repo.all_books())
            popularity = PopularityRecommender(repo.all_books())
            ranker = HybridRanker(repo.all_books())
            diversity = MMRDiversityReranker()
            orchestrator = LocalSwarmOrchestrator(content, cf, popularity, ranker, diversity)
            _MODEL_CACHE[data_dir_key] = (repo, content, cf, popularity, ranker, diversity, orchestrator)
        self.repo, self.content, self.cf, self.popularity, self.ranker, self.diversity, self.orchestrator = _MODEL_CACHE[data_dir_key]
        self.history = JsonlHistoryStore(history_path) if history_path else None

    def recommend(self, user_id: str, query: str, top_k: int = 10):
        user = self.repo.get_user(user_id)
        response = self.orchestrator.run(query, user, top_k=top_k)
        if self.history:
            self.history.append(response)
        return response
