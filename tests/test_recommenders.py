from book_swarm_recommender.data_loader import DataRepository
from book_swarm_recommender.recommenders.content import ContentBasedRecommender
from book_swarm_recommender.recommenders.collaborative import ItemBasedCollaborativeFilter
from book_swarm_recommender.recommenders.popularity import PopularityRecommender
from book_swarm_recommender.recommenders.hybrid import HybridRanker
from book_swarm_recommender.recommenders.diversity import MMRDiversityReranker

def test_content_scores_have_components():
    repo = DataRepository("data")
    user = repo.get_user("U0001")
    model = ContentBasedRecommender(repo.all_books())
    scores = model.score("python software architecture", user)
    first = next(iter(scores.values()))
    assert {"content_score", "profile_score", "difficulty_score"} <= set(first)

def test_itemcf_scores_non_empty_for_known_user():
    repo = DataRepository("data")
    user = repo.get_user("U0001")
    cf = ItemBasedCollaborativeFilter(repo.reviews, repo.all_books(), top_neighbors=30, max_user_items=50)
    scores = cf.score(user)
    assert isinstance(scores, dict)
    assert len(scores) > 0

def test_hybrid_and_mmr_rank():
    repo = DataRepository("data")
    user = repo.get_user("U0001")
    content = ContentBasedRecommender(repo.all_books()).score("data science machine learning", user)
    cf = ItemBasedCollaborativeFilter(repo.reviews, repo.all_books(), top_neighbors=20, max_user_items=40).score(user)
    pop = PopularityRecommender(repo.all_books()).score()
    ranked = HybridRanker(repo.all_books()).rank(content, cf, pop, exclude_book_ids=set(user.liked_books), limit=30)
    reranked = MMRDiversityReranker().rerank(ranked, 10)
    assert len(reranked) == 10
    assert reranked[0].score >= reranked[-1].score or reranked[0].diversity_penalty <= 1
