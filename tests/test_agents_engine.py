from book_swarm_recommender.engine import BookRecommendationEngine

def test_engine_recommendation_response():
    engine = BookRecommendationEngine("data")
    response = engine.recommend("U0001", "recommend machine learning and data science books", top_k=6)
    assert len(response.recommendations) == 6
    assert response.trace[0].agent == "RouterAgent"
    assert any(step.agent == "ExplainAgent" for step in response.trace)
    assert response.recommendations[0].reasons

def test_engine_path_query():
    engine = BookRecommendationEngine("data")
    response = engine.recommend("U0002", "give me a reading path for software engineering", top_k=5)
    assert response.intent.need_path is True
    assert response.study_path
