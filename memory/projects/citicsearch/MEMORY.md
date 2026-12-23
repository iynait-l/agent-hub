# Project Memory — CiticSearch

- **索引范围**（详见 `D:\CiticSearch\README.md`）: 仅对 PDF / DOCX / PPTX 做正文全文索引；Excel 及其他文件类型仅索引元数据；OCR 默认关闭。
- **定时任务**: 计划任务 `CiticSearch-NightlyIndex` 曾配置为每日中午（GMT+8）仅在接通交流电时运行且无补跑，排查索引陈旧时优先检查任务状态。
