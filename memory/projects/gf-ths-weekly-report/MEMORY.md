# Project Memory — 广发同花顺 ETF 周报

- **临时文件存放与清理规则** (`feedback_temp_dir_policy.md`): 在本工作区执行任务时，所有临时脚本、中间文本（如 ETF `check-text` 检查文件）或临时数据统一写入 `./.tmp_antigravity`，任务交付前清理删除该目录，不在工作区根目录遗留临时文件。
- **周报交付与来源格式**: 全文最后另起一行统一以“来源：”汇总来源并注明对应条目，正文不插链接；写作避免不必要的防御性套话。
- **技能与主库位置**: 统一路由技能位于 `skills/gf-ths/`（与 `~/.agents/skills/gf-ths/` 同步），4 个子技能与共享 SQLite 主库位于 `skills/gf-ths/subskills/`。
