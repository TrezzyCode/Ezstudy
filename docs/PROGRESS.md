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

下一步
- 阶段 3：解析增强（OCR 提示、多文件合并）、知识点树输出格式定稿、考点优先级规则文档。
