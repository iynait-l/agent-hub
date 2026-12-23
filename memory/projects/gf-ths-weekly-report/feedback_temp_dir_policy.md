---
title: 临时文件存放与清理规则
description: 临时文件统一写入 ./.tmp_antigravity 并在任务结束后清除
type: feedback
updatedAt: '2026-12-10T01:00:09.074Z'
---
**Why:** 用户明确要求在当前工作区执行任务时，所有临时文件都写入 `./.tmp_antigravity` 目录，并在任务完成后清除。
**How to apply:** 每次任务需要创建临时脚本、中间文本（例如 ETF `check-text` 检查文件）或临时数据时，统一放在当前工作目录下的 `./.tmp_antigravity` 中，任务交付前清理删除该目录及其中内容，不在工作区根目录或系统其他目录遗留临时文件。
