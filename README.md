# 基于 Swarm 思想的多智能体大规模图书推荐系统

本项目是《高级软件工程》课程软件项目。系统面向图书推荐场景，采用本地 Swarm 式多智能体流水线，将用户需求解析、候选召回、混合排序、多样性重排、推荐解释和阅读路径生成拆分为多个 Agent 协作完成。

## 数据集规模

仓库内置 `data/` 中的数据采用 Book-Crossing 兼容字段设计，并扩展到较大的课程演示规模：

- 用户数：800
- 图书数：2400
- 评分/评论记录数：72000
- 离线评估样例数：100

此外，项目提供 `scripts/prepare_bookcrossing.py`，可以将公开 Book-Crossing 原始 CSV 文件处理成本项目格式。Book-Crossing 公开数据集包含 278,858 名用户、271,379 本书和 1,149,780 条评分记录。

## 技术特点

1. 多智能体编排：RouterAgent、RequirementAgent、CandidateAgent、RankingAgent、DiversityAgent、ExplainAgent、PathAgent。
2. 混合推荐算法：TF-IDF 内容召回 + Item-based 协同过滤 + 用户画像匹配 + 难度匹配 + 热度基线。
3. 多样性控制：使用 MMR 重排序减少推荐列表主题单一化。
4. 可解释推荐：输出每本书的内容得分、协同过滤得分、画像匹配得分、热度得分和推荐理由。
5. 离线评估：支持 Precision@K、Recall@K、NDCG@K、HitRate@K。
6. 工程化设计：数据层、推荐层、智能体层、评估层、CLI 层分离，并配套 pytest 测试。

## 项目结构

```text
book_swarm_recommender/
├── agents.py                       # 多智能体协作逻辑
├── engine.py                       # 系统统一入口
├── data_loader.py                  # 数据访问层
├── schema.py                       # 数据结构定义
├── recommenders/
│   ├── content.py                  # TF-IDF 内容推荐
│   ├── collaborative.py            # ItemCF 协同过滤
│   ├── hybrid.py                   # 混合排序
│   ├── diversity.py                # MMR 多样性重排
│   └── popularity.py               # 热门度基线
├── evaluation/
│   ├── metrics.py                  # Precision/Recall/NDCG
│   └── evaluator.py                # 离线评估器
└── dataset/stats.py                # 数据集统计

data/
├── books.json                      # 2400 本图书
├── users.json                      # 800 个用户画像
├── reviews.csv                     # 72000 条评分/评论
├── eval_cases.json                 # 离线评估样例
└── dataset_info.json               # 数据说明
```

## 安装

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 运行推荐

```bash
python main.py recommend --data-dir data --user-id U0001 --query "recommend advanced artificial intelligence and machine learning books" --top-k 8 --out outputs/example_result.md
```

## 查看数据集统计

```bash
python main.py stats --data-dir data --out outputs/dataset_stats.json
```

## 运行离线评估

```bash
python main.py evaluate --data-dir data --k 10 --out outputs/evaluation_result.json
```

## 运行测试

```bash
pytest -q
```

## 使用真实 Book-Crossing 数据

下载公开 Book-Crossing CSV 后，目录中应包含：

- `BX-Books.csv`
- `BX-Users.csv`
- `BX-Book-Ratings.csv`

然后执行：

```bash
python scripts/prepare_bookcrossing.py --raw-dir path/to/BX-CSV-Dump --out-dir data_bookcrossing --max-users 5000 --max-books 10000
python main.py stats --data-dir data_bookcrossing
python main.py evaluate --data-dir data_bookcrossing --k 10
```

## 说明

本项目不依赖外部大模型 API，可以离线运行。项目中的 “Swarm” 指多智能体任务分工、上下文传递和顺序 Handoff 思想；为了课程可复现性，系统采用本地 Python 类实现智能体编排。
