# 进度

## 阶段 0–1：定位与调研（已完成，2026-12-18）

- 名称：EzStudy（Skill 名 `ezstudy`）。
- 定位：方案 A「CS 课程的可视化复习包」，临考路线优先。
- 调研报告：同类项目对比、空白点、Skill 规范、可行性（见项目内调研文档）。
- 阶段 0 未回复的问题按推荐执行：v0.1 约 3 周 × 每天 2 小时；SKILL.md 英文、输出跟随用户语言；v0.1 不做桌面或网页入口。

## 阶段 2：架构与最小版本（已完成，2026-12-18）

已完成
- `docs/ARCHITECTURE.md`、`docs/DESIGN.md`。
- `SKILL.md` 初稿（104 行，description 667 字符），6 份 references。
- `extract_slides.py`：PDF / PPTX / TXT / MD 逐页提取，含备注、加粗、考试关键词、未读页、跨文件重复页；只用标准库。
- `knowledge_map.py`：校验知识点树并输出 Mermaid 与单文件 HTML。
- 最小流程跑通：自编 OS 调度课件 → 提取 → 知识点树 → 知识地图（`examples/os-scheduling/`）。
- 18 个单元测试通过；官方 `skills-ref` 校验 0 错误；Mermaid 用 mermaid-cli 实际渲染通过。

进行中
- 无。

风险
- claude.ai 对话内 Mermaid 渲染、PPTX 上传尚未实测。
- 诊断与路线推荐目前只是 SKILL.md 中的规则，还没有评测集验证。

## 阶段 3：解析、知识点树与考点优先级（已完成，2026-12-18）

已完成
- 解析增强：读不到的页存成图片（`unread-pages/`）供模型看图；有 Tesseract 时自动 OCR；粘贴文本支持 `--- p.N ---` 并保留原页码。
- 每页「考点信号」：考试词、例题、小结页、重复术语、加粗，给出分数、提示与理由。
- 知识点树定稿：新增 `question_types`（概念、代码跟踪、手算、设计、对比）与 `keywords`（缩写与中英文别名），并写明多文件合并规则。
- `priority_list.py`：按「材料明确 / 推断 / 补充」分组，按临考顺序排列；可读入往年题重新排序并列出每一处变化。
- `exam-prioritization.md` 重写：信号与分级规则、往年题流程、IT/CS 五类题型表。`no-script-fallback.md` 补充读不到页与粘贴格式。
- 25 个单元测试通过；skills-ref 0 错误。

风险
- 往年题按词匹配，题目不点名概念时会漏；已要求模型人工复核。
- PPTX 的未读页要靠 LibreOffice 转 PDF 才能渲染，claude.ai 环境是否有 LibreOffice 未实测。

下一步
- 阶段 4：三种路线的详细设计（`modes.md`）与每种路线的完整示例。完成后停下等确认。
