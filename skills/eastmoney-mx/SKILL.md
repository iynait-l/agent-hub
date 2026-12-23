---
name: eastmoney-mx
description: 东方财富/妙想金融数据与投研分析统一路由入口。仅在需要通过东方财富数据库查询行情/估值/财报/宏观数据、自然语言选股选基、检索公开公告与财经资讯，或生成东财体系的可比公司表、财报点评、行业/个股/专题报告及单票单基诊断时使用。不用于普通非金融问答、本地 D:\citic 文档检索（请用 local-document-search）、中信内部研报检索（请用 citics-research MCP）或个人定制卖方写作工作流。
---

# 东方财富 / 妙想（Eastmoney MX）统一路由入口

本 Skill 收拢了 14 个东方财富妙想子技能，所有原版说明与脚本均位于当前目录的 `subskills/<子技能名>/` 下。

## 一、数据源分工边界（先判断，再调用）

在进入本路由前，先确认是否真的需要东财接口，避免抢跑其他专职工具：
- **中信证券内部研报/观点/会议纪要**：优先使用 `citics-research` MCP；
- **本地 `D:\citic` 文档库**：优先使用 `local-document-search`；
- **精准量化行情/财务表/结构化指标**：优先按需选用 `tushareMcp` 或 `wind-mcp-skill`；
- **个人卖方策略段落改写 / 广发周报 / 研报转 PPTX**：优先使用对应的专属 Skill（`complete-sell-side-strategy-paragraphs`、`gf-ths`、`institutional-research-docx-to-slides`）；
- **自然语言查数出表（xlsx/csv）、公开公告/新闻检索、条件选股选基、或需要调用东财 API 生成标准研报/可比公司 Excel/单票单基诊断**：进入本 Skill 路由。

## 二、路由表

根据用户任务从下表选择**最精准的 1 个子技能**（查数 + 查新闻可组合调用，勿在同类中重复调用）：

### A. 数据查询、资讯检索与筛选（优先轻量工具）

| 任务场景 | 子技能名（`subskills/<name>`） | 主脚本 | 典型输出 |
| :--- | :--- | :--- | :--- |
| 自然语言查 A/港/美股、基金、债券行情、财务、估值 | `mx-finance-data` | `scripts/get_data.py` | xlsx + Markdown |
| 检索公开公告、研报、财经新闻、交易所动态、政策 | `mx-finance-search` | `scripts/get_data.py` | 结构化检索结果 |
| 查询全球及中国宏观经济数据（GDP/CPI/社融/PMI等） | `mx-macro-data` | `scripts/get_data.py` | csv + 数据说明 |
| 多维度自然语言条件选股 / 筛基金 / 筛债券 | `mx-stocks-screener` | `scripts/get_data.py` | csv + 筛选说明 |
| 跨数据+资讯+科普的东财一站式智能问答（仅在前述 4 个单工具无法覆盖时再用） | `mx-financial-assistant` | `scripts/generate_answer.py` | 综合问答 |

### B. 分析与研报生成（明确需要成文报告或诊断时调用）

| 任务场景 | 子技能名（`subskills/<name>`） | 主脚本 | 适用边界 |
| :--- | :--- | :--- | :--- |
| A股可比公司估值与经营指标对比（生成主题化 Excel） | `comparable-company-analysis` | `scripts/get_data.py` | 仅限 A 股单目标同业可比 |
| 上市公司财报/业绩点评与盈利分析（A/港/美/北交） | `stock-earnings-review` | `scripts/call_review_api.py` | 季报/半年报/年报业绩点评 |
| 行业/个股定期跟踪报告（日报/周报/月报） | `industry-stock-tracker` | `scripts/generate_industry_stock_tracker_report.py` | 持续跟踪类文稿 |
| 指定行业深度研究报告 | `industry-research-report` | `scripts/get_data.py` | 行业系统性深度剖析 |
| 上市公司首次覆盖报告 / 个股深度研究报告 | `initiation-of-coverage-or-deep-dive` | `scripts/generate_deep_research_report.py` | 首次覆盖或个股全面深度 |
| 跨行业主题 / 政策 / 事件深度专题报告 | `topic-research-report` | `scripts/get_data.py` | 跨行业专题研究 |
| A股单票概括性综合诊断（“这只股票怎么样”） | `stock-diagnosis` | `scripts/get_data.py` | 仅限沪深京 A 股单票 |
| 公募基金单基综合诊断（“这只基金怎么样”） | `fund-diagnosis` | `scripts/get_data.py` | 仅限单只公募基金 |
| A股市场每日热点与热门股发现 | `stock-market-hotspot-discovery` | `scripts/get_data.py` | 盘面热点与热股梳理 |

## 三、执行规范

1. **按需读取子技能文档**：选定目标子技能后，先读取当前目录下的 `subskills/<子技能名>/SKILL.md`（若存在 `BUSINESS_LOGIC.md` 或 `references/`，按需一并阅读），严格遵循其参数格式与注意事项。
2. **相对路径执行脚本**：使用 Python 运行 `subskills/<子技能名>/scripts/<脚本名>`，切勿凭记忆猜参数。
3. **事实边界**：所有由东财脚本返回的数据须标注来源为“东方财富 / 妙想”，不得编造未返回的财务或行情数字；若接口报错或限流，直接向用户说明并建议切换至 `tushareMcp` 或 `wind-mcp-skill`。
