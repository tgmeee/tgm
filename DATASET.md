# 数据集说明

本项目在 `data/` 中提供了一个规模化图书推荐数据集，字段设计兼容公开 Book-Crossing 数据集的核心实体：用户、图书、评分/评论。

## 内置数据规模

| 文件 | 内容 | 规模 |
|---|---|---:|
| `books.json` | 图书元数据，包括标题、作者、出版社、类别、标签、难度、平均评分、评论数和摘要 | 2400 本 |
| `users.json` | 用户画像，包括年龄、地区、兴趣类别、偏好难度和历史喜欢图书 | 800 个用户 |
| `reviews.csv` | 用户-图书评分/评论记录，包括 rating、timestamp、review_text | 72000 条 |
| `eval_cases.json` | 离线评估用例，每条包含 user_id、query 和相关图书集合 | 100 条 |

## 与公开数据集的关系

课程项目需要能直接运行，所以仓库内置了较大规模的可复现实验数据。同时，`scripts/prepare_bookcrossing.py` 可以把公开 Book-Crossing 原始 CSV 转成本项目格式。公开 Book-Crossing 数据集由 Cai-Nicolas Ziegler 等收集，包含大规模用户、图书和评分记录，适合做真实图书推荐实验。

## 字段示例

`reviews.csv` 字段：

```csv
user_id,book_id,rating,timestamp,review_text
U0001,B00001,5,2024-06-01,useful and clear; user interest=computer_science/data_science; category=computer_science
```

## 生成方式

内置数据由固定随机种子生成，保证不同机器运行结果一致。生成逻辑模拟真实推荐数据中的三个特点：

1. 用户兴趣影响评分分布；
2. 图书类别和难度影响用户偏好；
3. 少数热门图书获得更多评论，形成推荐系统中常见的热度偏置。
