from pathlib import Path
from book_swarm_recommender.engine import BookRecommendationEngine
from book_swarm_recommender.evaluation.evaluator import OfflineEvaluator
from book_swarm_recommender.evaluation.metrics import precision_at_k, recall_at_k, ndcg_at_k
from book_swarm_recommender.reporting import save_markdown
from book_swarm_recommender.history import JsonlHistoryStore

def test_metrics():
    rec = ["a", "b", "c"]
    rel = {"a", "c", "d"}
    assert precision_at_k(rec, rel, 3) == 2/3
    assert recall_at_k(rec, rel, 3) == 2/3
    assert ndcg_at_k(rec, rel, 3) > 0

def test_offline_evaluator_runs_subset():
    engine = BookRecommendationEngine("data")
    cases = engine.repo.load_eval_cases()[:5]
    result = OfflineEvaluator(engine).evaluate_cases(cases, k=5)
    assert result["num_cases"] == len(cases)
    assert "ndcg_at_k" in result

def test_markdown_and_history(tmp_path):
    engine = BookRecommendationEngine("data", history_path=tmp_path/"history.jsonl")
    response = engine.recommend("U0003", "recommend literature novels", top_k=3)
    out = tmp_path / "rec.md"
    save_markdown(response, out)
    assert out.exists() and "图书推荐结果" in out.read_text(encoding="utf-8")
    hist = JsonlHistoryStore(tmp_path/"history.jsonl").read_all()
    assert len(hist) == 1
