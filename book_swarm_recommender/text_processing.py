from __future__ import annotations
import re
from typing import Iterable, List, Sequence, Set

TOKEN_RE = re.compile(r"[a-zA-Z0-9_\u4e00-\u9fff]+")
STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "to", "for", "with", "in", "on", "by", "is", "are",
    "book", "books", "recommend", "recommendation", "want", "need", "please", "about",
    "给我", "推荐", "图书", "书", "一些", "关于", "适合", "学习", "入门", "进阶"
}
SYNONYMS = {
    "ai": ["artificial", "intelligence", "machine", "learning", "deep"],
    "ml": ["machine", "learning", "data", "model"],
    "programming": ["python", "java", "software", "coding"],
    "software": ["engineering", "design", "architecture", "testing"],
    "history": ["world", "civilization", "culture"],
    "business": ["management", "economics", "finance"],
    "novel": ["fiction", "literature", "story"],
    "beginner": ["basic", "introduction", "starter"],
    "advanced": ["expert", "deep", "professional"],
    "人工智能": ["ai", "machine", "learning", "deep"],
    "软件工程": ["software", "engineering", "architecture", "testing"],
    "历史": ["history", "civilization", "culture"],
    "小说": ["fiction", "novel", "literature"],
}
CATEGORY_ALIASES = {
    "computer_science": {"computer", "computing", "programming", "python", "java", "algorithm", "software", "ai", "人工智能", "软件工程", "算法"},
    "data_science": {"data", "statistics", "machine", "learning", "ml", "analytics", "数据", "机器学习"},
    "literature": {"novel", "fiction", "literature", "story", "poetry", "小说", "文学"},
    "history": {"history", "civilization", "war", "culture", "历史", "文明"},
    "business": {"business", "management", "finance", "economics", "startup", "商业", "管理"},
    "psychology": {"psychology", "mind", "cognitive", "behavior", "心理"},
    "science": {"science", "physics", "biology", "chemistry", "astronomy", "科学"},
}

def tokenize(text: str) -> List[str]:
    tokens = [m.group(0).lower() for m in TOKEN_RE.finditer(text or "")]
    return [t for t in tokens if t not in STOPWORDS and len(t) > 1]

def expand_query_terms(text: str) -> List[str]:
    terms = set(tokenize(text))
    for token in list(terms):
        for extra in SYNONYMS.get(token, []):
            terms.add(extra)
    return sorted(terms)

def infer_categories(text: str) -> List[str]:
    terms = set(expand_query_terms(text))
    cats = []
    for cat, words in CATEGORY_ALIASES.items():
        if terms & words:
            cats.append(cat)
    return cats

def infer_difficulty(text: str) -> str | None:
    t = text.lower()
    if any(x in t for x in ["beginner", "basic", "intro", "入门", "基础", "初学"]):
        return "beginner"
    if any(x in t for x in ["advanced", "expert", "深入", "高级", "进阶"]):
        return "advanced"
    if any(x in t for x in ["intermediate", "中级", "系统"]):
        return "intermediate"
    return None

def keyword_overlap(a: Iterable[str], b: Iterable[str]) -> float:
    sa, sb = set(map(str.lower, a)), set(map(str.lower, b))
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)
