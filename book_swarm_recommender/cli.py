from __future__ import annotations
import argparse
import json
from pathlib import Path
from .engine import BookRecommendationEngine
from .reporting import save_markdown
from .evaluation.evaluator import OfflineEvaluator
from .dataset.stats import DatasetProfiler

def build_parser():
    parser = argparse.ArgumentParser(description="Swarm-style multi-agent hybrid book recommender")
    sub = parser.add_subparsers(dest="command", required=True)
    rec = sub.add_parser("recommend", help="Generate recommendations")
    rec.add_argument("--data-dir", default="data")
    rec.add_argument("--user-id", required=True)
    rec.add_argument("--query", required=True)
    rec.add_argument("--top-k", type=int, default=10)
    rec.add_argument("--out", default="outputs/recommendation.md")
    rec.add_argument("--history", default="outputs/history.jsonl")
    ev = sub.add_parser("evaluate", help="Run offline evaluation")
    ev.add_argument("--data-dir", default="data")
    ev.add_argument("--k", type=int, default=10)
    ev.add_argument("--out", default="outputs/evaluation_result.json")
    st = sub.add_parser("stats", help="Describe dataset")
    st.add_argument("--data-dir", default="data")
    st.add_argument("--out", default="outputs/dataset_stats.json")
    return parser

def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.command == "recommend":
        engine = BookRecommendationEngine(args.data_dir, history_path=args.history)
        response = engine.recommend(args.user_id, args.query, top_k=args.top_k)
        save_markdown(response, args.out)
        print(json.dumps(response.to_dict(), ensure_ascii=False, indent=2)[:2000])
        print(f"\nSaved markdown to {args.out}")
    elif args.command == "evaluate":
        engine = BookRecommendationEngine(args.data_dir)
        result = OfflineEvaluator(engine).evaluate_cases(engine.repo.load_eval_cases(), k=args.k)
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({k:v for k,v in result.items() if k != 'rows'}, ensure_ascii=False, indent=2))
    elif args.command == "stats":
        repo = __import__('book_swarm_recommender.data_loader', fromlist=['DataRepository']).DataRepository(args.data_dir)
        result = DatasetProfiler(repo).summarize()
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
        print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
