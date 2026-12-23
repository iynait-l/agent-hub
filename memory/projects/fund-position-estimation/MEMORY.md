# Project Memory — 基金仓位估计

- **核心数据与更新脚本**（2026-12 快照，实操前核对最新文件）:
  - 基金样本池：`Data/基金样本池基本表.csv`；更新器 `Scripts/update_fund_sample_pool.py`（支持 `--dry-run` / `--csv`）；说明 `About/基金样本池基本表数据说明.md`。
  - 季度净值与股票仓位：`Data/基金总仓位与规模表`；更新器 `Scripts/update_fund_quarterly.py`。
  - 指数日收益：`Scripts/update_index_returns.py`（使用原工作簿指数名称作表头）；说明 `About/一级行业与中债指数日涨跌幅数据说明.md`。
- **口径注意**:
  - 持仓权重为个股占股票总市值的比例；季报前十大持仓不能代替基金总仓位，仓位可靠时才由持仓推算，否则记 `N/A`。
  - 复权净值宽表文件名含“日收益”但实际数值为净值水平，使用前先核验字段。
