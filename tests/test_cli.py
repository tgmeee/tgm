from pathlib import Path
from book_swarm_recommender.cli import main

def test_cli_stats(tmp_path):
    out = tmp_path / "stats.json"
    main(["stats", "--data-dir", "data", "--out", str(out)])
    assert out.exists()

def test_cli_recommend(tmp_path):
    out = tmp_path / "rec.md"
    hist = tmp_path / "history.jsonl"
    main(["recommend", "--data-dir", "data", "--user-id", "U0001", "--query", "python programming", "--top-k", "3", "--out", str(out), "--history", str(hist)])
    assert out.exists() and hist.exists()
