from __future__ import annotations
from pathlib import Path
from .schema import RecommendationResponse

def response_to_markdown(response: RecommendationResponse) -> str:
    lines = [f"# 图书推荐结果", "", f"用户：`{response.user_id}`", f"查询：{response.query}", "", "## 推荐列表"]
    for idx, item in enumerate(response.recommendations, start=1):
        lines.append(f"{idx}. **{item.book.title}**（{', '.join(item.book.authors)}，{item.book.year}）")
        lines.append(f"   - 综合分：{item.score:.4f}；内容：{item.content_score:.3f}；协同：{item.collaborative_score:.3f}；画像：{item.profile_score:.3f}；热度：{item.popularity_score:.3f}")
        lines.append(f"   - 类别：{', '.join(item.book.categories)}；难度：{item.book.difficulty}")
        lines.append(f"   - 推荐理由：{'；'.join(item.reasons)}")
    if response.study_path:
        lines.extend(["", "## 阅读路径"])
        lines.extend([f"- {step}" for step in response.study_path])
    lines.extend(["", "## 多智能体执行轨迹"])
    for step in response.trace:
        lines.append(f"- {step.agent}: {step.action} - {step.detail}")
    return "\n".join(lines) + "\n"

def save_markdown(response: RecommendationResponse, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(response_to_markdown(response), encoding="utf-8")
