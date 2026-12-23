v1

## User Profile

The user works on Chinese financial research and Excel/PPT deliverables.

## User preferences

No reusable user preferences are supported by the available sources.

## General Tips

- Treat dated data counts, availability, and output paths as snapshots; re-check the live workspace.

## What's in Memory

### CITICS Responses proxy — D:\citic\citicsharness2api

#### 2026-12-03

- rollout_summaries/2026-12-03T03-23-30-OPVe-citics_responses_proxy_capture_qwen_release.md — 网站网络观察、获用户批准后实现本地 Node Responses 风格代理，并打包发布；thread_id=01a239ed-b7c5-77b1-85d6-d572ef66f908
  - 项目：`D:\citic\citicsharness2api`；使用可见 Chrome 的登录会话、SQLite 持久化会话映射，支持文本 JSON/SSE、模型与思考等级及配额查询。`agent.md`、`README.md` 和 `release/citics-responses-proxy-v0.1.0.zip` 记录使用与发布；发布包不含认证资料。
  - 实测两种模型的文本响应、流式续聊和持久化检索；干净解压包验证就绪、模型和配额，未验证附件、工具、所有模型或重启后 cookie 存活。网站接口为观察结果，非公开 API 保证；既有 Chrome 窗口曾被要求保持打开，当前状态未知。不要提取或披露凭据。

### 周策略文档检索

#### 2026-11-30

- rollout_summaries/2026-11-30T02-28-07-tMRA-weekly_strategy_tech_sector_chip_distribution.md — 找到测算科技板块交易筹码分布的周策略，含存续加权筹码模型和行业、主题图表的页码；thread_id=01a22a47-f1f9-7512-ae49-b0fd19f6eda2
  - 报告：《A股策略聚焦20260810—修复的进度》，目录 `D:\citic\【【【【【周策略】】】】】\260808\`，第9–12页。

### 主动权益基金板块仓位研究

#### 2026-11-28

- rollout_summaries/2026-11-28T10-59-03-igaF.md — 基于方法说明、测算底稿和日度超配序列撰写基金板块仓位分析，含被动漂移拆解及指定历史时期的逐日匹配；thread_id=01a221ce-fd4d-76c2-a990-96d7bf612dd5
  - 方法说明：`D:\citic\【【【【【周策略】】】】】\261126\主动权益基金板块仓位日度测算方法说明_通俗解读版.docx`；底稿反事实无法仅凭存值独立复现。

### 创业板做市制度采访

#### 2026-11-27

- rollout_summaries/2026-11-27T03-12-54-uNhh-cyberport_market_making_interview_source_corrections.md — 券商首席策略分析师采访答复的来源和交付要求经多次修正；第二问最终须完全摘抄重组周策略原文、逐段注明来源并直接在聊天汇报，早期 DOCX 不含最终修订；thread_id=01a21afd-ddd3-7d93-a05e-af2947c6fa13
  - 第二问未找到直接论述做市商逆向报价及配套机制的原文，不能将改写冒充摘录。

### 基金仓位估计 — D:\citic\基金仓位估计

#### 2026-12-02

- rollout_summaries/2026-12-02T08-14-24-0k3y-tushare_fund_quarterly_data_2009_2026.md — 报告完成 2009Q4–2026Q3 的 68 期基金净值与股票仓位 CSV，使用当时 4,306 只基金的样本池；结构和示例经核验，非逐项独立核验；thread_id=01a235d1-b1bc-7523-86b9-4144aade294c
  - 数据与更新器：`D:\citic\基金仓位估计\Data\基金总仓位与规模表`；`D:\citic\基金仓位估计\Scripts\update_fund_quarterly.py`。仓位可靠时才由持仓数据推算，否则为 N/A；2026Q2–Q3 与此前使用的净值字段不同，详见来源。

- rollout_summaries/2026-12-02T06-21-21-4sOG-index_returns_csv_named_headers_doc_permission_inheritance.md — 指数日收益 CSV 及更新器改用原工作簿中的指数名称作表头，数据行保持不变，验证继承 Data 权限；thread_id=01a2356a-3107-7ac0-bb4c-12bf59e612f6
  - 文档：`D:\citic\基金仓位估计\About\一级行业与中债指数日涨跌幅数据说明.md`；更新器：`D:\citic\基金仓位估计\Scripts\update_index_returns.py`。

#### 2026-12-01

- rollout_summaries/2026-12-01T06-53-49-MgmH-_______tushare_updaters_csv_acl_docs.md — 指数收益、A/H 行业与自由流通市值更新器及项目文档，记录数据来源限制、CSV 转换和 VS Code 权限问题修复；thread_id=01a23061-8ccb-7e11-aa6c-64ed2d9a6f6f
  - 文档：`D:\citic\基金仓位估计\About\基金仓位估计数据与更新脚本说明.md`；港股历史行业与市值依赖旧 Wind 快照，CSV 的 ACL 权限曾修复。
- rollout_summaries/2026-12-01T07-13-00-RFj8-choice_fund_sample_pool.md — Choice 公募初始基金样本池及增量更新器：按偏股混合型、普通股票型筛选，2026-12-01 为 4,306 条；更新终止日期、追加新基金且保留旧记录，真实运行及模拟检查通过；thread_id=01a23073-1e0e-7f62-ad87-9e7223fdec1e
  - 文件：`D:\citic\基金仓位估计\data\基金样本池基本表.csv`；`D:\citic\基金仓位估计\Scripts\update_fund_sample_pool.py`，支持 `--dry-run` 和 `--csv`。说明文档：`D:\citic\基金仓位估计\About\基金样本池基本表数据说明.md`；使用前核对数据口径和当前状态。

#### 2026-11-26

- rollout_summaries/2026-11-26T09-57-03-SqzO-tushare_fund_adjusted_nav_parquet_and_readme.md — 基金复权净值宽表，文件名含日收益但数值为净值水平；thread_id=01a21749-81b5-7f41-ba80-06fe3923f364
- rollout_summaries/2026-11-26T09-12-15-pakS-tushare_mutual_fund_holdings_nav_and_quarterly_fields.md — 持仓与季报字段测试，三季报前十持仓不能代替总仓位；thread_id=01a21720-80d9-7df1-93f8-6e9a54e88b6e
- rollout_summaries/2026-11-26T09-32-27-lYX1-tushare_fund_quarterly_csv_and_data_guide.md — 旧 12 季度数据集已被 12 月 2 日范围和样本取代；thread_id=01a21732-fe82-7152-ad93-905b425e1e43
- rollout_summaries/2026-11-26T09-50-27-hqHT-tushare_fund_stock_holdings_json_and_readme.md — 12 期基金持仓 JSON；用户纠正权重为个股占股票总市值的比例；thread_id=01a21743-7989-7890-b73e-db1d3d04bfd1

### 广发同花顺 ETF weekly report

#### 2026-11-26

- rollout_summaries/2026-11-26T06-37-31-VcDL-gf_ths_weekly_etf_report_2026_11_26.md — 依据用户提纲在聊天交付热点和后市展望正文；用户针对该稿纠正无需防御性语言，158101 标注募集期，未更新数据库；thread_id=01a21692-d493-72b0-b377-c15926af31b9

#### 2026-11-19

- rollout_summaries/2026-11-19T01-53-56-8gtX-gf_ths_weekly_etf_outline_news_revisions_2026_11_19_26.md — 11月19日提纲与正文及26日草稿；512410经外部核验，当时数据库未查到；thread_id=01a1f182-b0aa-7e11-980c-aeb463a40e51

#### 2026-11-12

- rollout_summaries/2026-11-12T01-24-01-9el8-guangfa_etf_weekly_news_skill_and_source_format.md — ETF 热点新闻技能从提纲扩写，校验数据库产品；用户纠正该周报流程统一在全文最后单独一行列“来源：”，并已更新相关技能；thread_id=01a1cd5a-c936-7883-825f-db445915f05e
- rollout_summaries/2026-11-12T05-45-29-1Sdi-gf_ths_router_update_db_and_integrated_zip.md — 建立 `gf-ths` 唯一路由及内部写作和 DOCX 数据库更新流程，近期条目优先；记录入库修复、自动任务与集成 ZIP；thread_id=01a1ce4a-28bc-7b32-831f-702a70c2d908
  - 11 月 26 日定时运行初次失败，获许可重试成功；新环境需指定源目录并另设自动化。

### Local document search — D:\CiticSearch

#### 2026-11-11

- rollout_summaries/2026-11-11T13-42-41-xJ8p-qiu_xiang_china_manufacturing_overseas_expansion.md — 检索裘翔关于中国制造业出海的三份报告及页码，涵盖全球布局、定价权和盈利；PPT 外链图表未核验；thread_id=01a1cad8-b1ea-77a3-8dc0-06dffe21b9b5
- rollout_summaries/2026-11-11T09-00-57-tQAV-citicsearch_local_index_and_daily_ac_power_check.md — Implemented and audited local search and scheduled indexing; thread_id=01a1c9d6-c402-7c72-9c46-abc654f991d9
  - `D:\CiticSearch\README.md`: PDF/DOCX/PPTX content indexed; other types metadata-only, OCR off, extraction exceptions remain.
  - `CiticSearch-NightlyIndex` was daily noon GMT+8 on AC power without catch-up; verify settings.


### Older Memory Topics

#### 研究与工具

- Q3 盈利仪表盘图表及底稿：rollout_summaries/2026-11-25T00-53-38-WWiU-finance_dashboard_q3_chart_toggles_workpaper_downloads.md；Excel 图表插件 v1.3 仅定向检查通过：rollout_summaries/2026-11-16T03-27-31-HOsG-citics_charts_addin_v1_1_to_v1_3.md。
- 述职逐字稿未记录批准：rollout_summaries/2026-11-23T05-42-31-ISWs-2026_annual_review_speech_draft.md；PPT 最终验证缺少依赖：rollout_summaries/2026-11-22T11-36-13-Mzcl-__ppt.md。

#### 策略与财报研究

- 周策略量化产品与流动性：rollout_summaries/2026-11-19T08-29-14-Xgg6-weekly_strategy_quant_liquidity_pdf.md；指数判断未经确认：rollout_summaries/2026-11-19T11-48-59-6w0S-lty_index_judgment_paragraphs.md。
- 基金申购与新发：rollout_summaries/2026-11-13T17-59-15-DljU-fund_subscriptions_versus_new_issuance_paragraph.md；盈利段落：rollout_summaries/2026-11-08T19-16-55-PoGi-sell_side_strategy_metrics_paragraph_completion.md；税收编辑未恢复：rollout_summaries/2026-11-07T17-19-27-Ok9A.md。
- 行业景气 Q2/Q3 比较：rollout_summaries/2026-11-07T07-36-35-AiyG-industry_diffusion_q2_q3_2026_deliverables.md；HS8 映射不确定：rollout_summaries/2026-09-23T22-54-46-2yle-hs8_industry_classification_excel_333_records.md；财报仪表盘 EXE 启动未验证：rollout_summaries/2026-09-02T05-53-26-ZglW-earnings_dashboard_axes_units_and_section_layout.md。
