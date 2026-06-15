from __future__ import annotations
from collections import Counter
from typing import Dict, List, Set
from .schema import AgentTraceStep, QueryIntent, RecommendationItem, RecommendationResponse, UserProfile
from .text_processing import expand_query_terms, infer_categories, infer_difficulty, tokenize
from .recommenders.content import ContentBasedRecommender
from .recommenders.collaborative import ItemBasedCollaborativeFilter
from .recommenders.popularity import PopularityRecommender
from .recommenders.hybrid import HybridRanker
from .recommenders.diversity import MMRDiversityReranker

class AgentContext(dict):
    """Shared context variables passed between local swarm-style agents."""

class RouterAgent:
    name = "RouterAgent"
    def run(self, query: str, ctx: AgentContext) -> None:
        q = query.lower()
        if any(x in q for x in ["path", "路线", "计划", "怎么学"]):
            intent = "path_recommendation"
            need_path = True
        elif any(x in q for x in ["why", "为什么", "理由", "解释"]):
            intent = "explain_recommendation"
            need_path = False
        else:
            intent = "book_recommendation"
            need_path = False
        ctx["intent_type"] = intent
        ctx["need_path"] = need_path
        ctx["trace"].append(AgentTraceStep(self.name, "route", f"识别请求类型为 {intent}"))

class RequirementAgent:
    name = "RequirementAgent"
    def run(self, query: str, ctx: AgentContext) -> None:
        terms = expand_query_terms(query)
        categories = infer_categories(query)
        difficulty = infer_difficulty(query)
        intent = QueryIntent(query, ctx.get("intent_type", "book_recommendation"), terms, categories, difficulty, ctx.get("need_path", False))
        ctx["intent"] = intent
        ctx["trace"].append(AgentTraceStep(self.name, "parse", f"抽取关键词 {terms[:8]}，类别 {categories or ['未限定']}，难度 {difficulty or '按用户画像'}"))

class CandidateAgent:
    name = "CandidateAgent"
    def __init__(self, content: ContentBasedRecommender, cf: ItemBasedCollaborativeFilter, popularity: PopularityRecommender):
        self.content = content
        self.cf = cf
        self.popularity = popularity
    def run(self, query: str, user: UserProfile, ctx: AgentContext) -> None:
        intent = ctx["intent"]
        ctx["content_scores"] = self.content.score(query, user, intent.difficulty)
        ctx["cf_scores"] = self.cf.score(user)
        ctx["pop_scores"] = self.popularity.score()
        ctx["trace"].append(AgentTraceStep(self.name, "retrieve", f"完成 TF-IDF 内容召回、ItemCF 协同过滤召回和热门度基线计算"))

class RankingAgent:
    name = "RankingAgent"
    def __init__(self, ranker: HybridRanker):
        self.ranker = ranker
    def run(self, user: UserProfile, ctx: AgentContext) -> None:
        exclude = set(user.liked_books)
        items = self.ranker.rank(ctx["content_scores"], ctx["cf_scores"], ctx["pop_scores"], exclude_book_ids=exclude, limit=300)
        ctx["ranked"] = items
        ctx["trace"].append(AgentTraceStep(self.name, "rank", "按内容、协同过滤、画像、难度和热度进行加权融合排序"))

class DiversityAgent:
    name = "DiversityAgent"
    def __init__(self, reranker: MMRDiversityReranker):
        self.reranker = reranker
    def run(self, top_k: int, ctx: AgentContext) -> None:
        selected = self.reranker.rerank(ctx["ranked"], top_k)
        ctx["recommendations"] = selected
        ctx["trace"].append(AgentTraceStep(self.name, "rerank", "使用 MMR 重排序提升推荐列表的主题多样性"))

class PathAgent:
    name = "PathAgent"
    def run(self, ctx: AgentContext) -> None:
        recs: List[RecommendationItem] = ctx.get("recommendations", [])
        if not recs:
            ctx["study_path"] = []
            return
        by_diff: Dict[str, List[str]] = {"beginner": [], "intermediate": [], "advanced": []}
        for item in recs:
            by_diff.setdefault(item.book.difficulty, []).append(item.book.title)
        path = []
        if by_diff.get("beginner"):
            path.append("第一阶段：阅读入门类图书，建立基本概念：" + "；".join(by_diff["beginner"][:2]))
        if by_diff.get("intermediate"):
            path.append("第二阶段：阅读中级图书，形成系统知识框架：" + "；".join(by_diff["intermediate"][:2]))
        if by_diff.get("advanced"):
            path.append("第三阶段：阅读高级图书，开展深入专题学习：" + "；".join(by_diff["advanced"][:2]))
        if not path:
            path.append("建议按推荐分数从高到低阅读，并结合自身兴趣进行取舍。")
        ctx["study_path"] = path
        ctx["trace"].append(AgentTraceStep(self.name, "plan", "根据推荐结果难度层次生成阶段式阅读路径"))

class ExplainAgent:
    name = "ExplainAgent"
    def run(self, ctx: AgentContext) -> None:
        for item in ctx.get("recommendations", []):
            if not item.reasons:
                item.reasons.append("综合得分较高")
            main_cat = item.book.categories[0] if item.book.categories else "综合"
            item.reasons.append(f"所属主题：{main_cat}，平均评分 {item.book.rating:.2f}，评论数 {item.book.review_count}")
        ctx["trace"].append(AgentTraceStep(self.name, "explain", "为每本书生成可解释推荐理由"))

class LocalSwarmOrchestrator:
    """Dependency-free local implementation of a Swarm-like handoff pipeline."""
    def __init__(self, content, cf, popularity, ranker, reranker):
        self.router = RouterAgent()
        self.requirement = RequirementAgent()
        self.candidate = CandidateAgent(content, cf, popularity)
        self.ranking = RankingAgent(ranker)
        self.diversity = DiversityAgent(reranker)
        self.path = PathAgent()
        self.explain = ExplainAgent()

    def run(self, query: str, user: UserProfile, top_k: int = 10) -> RecommendationResponse:
        ctx = AgentContext(trace=[])
        self.router.run(query, ctx)
        self.requirement.run(query, ctx)
        self.candidate.run(query, user, ctx)
        self.ranking.run(user, ctx)
        self.diversity.run(top_k, ctx)
        self.explain.run(ctx)
        self.path.run(ctx)
        return RecommendationResponse(
            user_id=user.id,
            query=query,
            intent=ctx["intent"],
            recommendations=ctx.get("recommendations", []),
            study_path=ctx.get("study_path", []),
            trace=ctx.get("trace", []),
        )
