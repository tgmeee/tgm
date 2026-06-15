from book_swarm_recommender.engine import BookRecommendationEngine
from book_swarm_recommender.reporting import save_markdown

engine = BookRecommendationEngine("data", history_path="outputs/history.jsonl")
response = engine.recommend("U0001", "recommend advanced artificial intelligence and machine learning books", top_k=8)
save_markdown(response, "outputs/example_result.md")
print("saved outputs/example_result.md")
