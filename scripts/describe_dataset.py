import json
from pathlib import Path
from book_swarm_recommender.data_loader import DataRepository
from book_swarm_recommender.dataset.stats import DatasetProfiler
repo = DataRepository("data")
result = DatasetProfiler(repo).summarize()
Path("outputs").mkdir(exist_ok=True)
Path("outputs/dataset_stats.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2))
