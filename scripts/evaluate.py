import json
from pathlib import Path
from book_swarm_recommender.engine import BookRecommendationEngine
from book_swarm_recommender.evaluation.evaluator import OfflineEvaluator

engine = BookRecommendationEngine("data")
result = OfflineEvaluator(engine).evaluate_cases(engine.repo.load_eval_cases(), k=10)
Path("outputs").mkdir(exist_ok=True)
Path("outputs/evaluation_result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({k:v for k,v in result.items() if k != 'rows'}, ensure_ascii=False, indent=2))
