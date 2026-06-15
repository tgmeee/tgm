from book_swarm_recommender.data_loader import DataRepository
from book_swarm_recommender.dataset.stats import DatasetProfiler

def test_large_dataset_loaded():
    repo = DataRepository("data")
    assert len(repo.books) >= 2000
    assert len(repo.users) >= 500
    assert len(repo.reviews) >= 50000

def test_dataset_profile():
    repo = DataRepository("data")
    stats = DatasetProfiler(repo).summarize()
    assert stats["num_books"] >= 2000
    assert stats["num_reviews"] >= 50000
    assert stats["density"] > 0
