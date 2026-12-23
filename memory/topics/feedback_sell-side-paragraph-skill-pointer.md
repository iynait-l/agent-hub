---
title: 卖方语言/完成卖方段落 Skill 路径与区分
description: 用户提到“卖方语言skill/完成卖方段落skill”时指向 complete-sell-side-strategy-paragraphs，而非 qiuxiang-strategy
type: feedback
updatedAt: 2026-12-22
---

当用户提到“卖方语言skill”或“完成卖方段落skill”时，指的是位于 `C:\Users\tianyilu\.agents\skills\complete-sell-side-strategy-paragraphs\SKILL.md` 的 `complete-sell-side-strategy-paragraphs`（及其 `references/style-guide.md` 与 `references/lty-style-corpus.txt`），而不是 `qiuxiang-strategy`。

- **原因**：2026-12-12 用户明确纠偏“不是裘翔skill，是完成卖方段落skill”。
- **执行方式**：今后只要用户要求用“卖方语言skill”或“完成卖方段落skill”改写/补全策略段落，直接激活/读取 `complete-sell-side-strategy-paragraphs` 及对应参考文件，不要误用 `qiuxiang-strategy`。
