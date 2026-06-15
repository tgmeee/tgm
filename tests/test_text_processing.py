from book_swarm_recommender.text_processing import tokenize, infer_categories, infer_difficulty, expand_query_terms

def test_tokenize_removes_stopwords():
    assert "python" in tokenize("Please recommend Python books")
    assert "recommend" not in tokenize("Please recommend Python books")

def test_infer_categories_cn_and_en():
    assert "computer_science" in infer_categories("软件工程 architecture testing")
    assert "literature" in infer_categories("小说 literature story")

def test_infer_difficulty():
    assert infer_difficulty("advanced deep learning") == "advanced"
    assert infer_difficulty("适合入门的书") == "beginner"

def test_expand_query_terms():
    terms = expand_query_terms("AI")
    assert "machine" in terms or "learning" in terms
