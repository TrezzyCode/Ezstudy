# 发布后 4 周运营日历

第 1 天 = 发布 Release 的那天，最好是工作日。每周至少发一次更新（哪怕很小），每次在 CHANGELOG 写清楚变化。issue 和 Discussions 48 小时内回复。

| 时间 | 发布 / 推广 | 产品 | 收录（门槛见 RELEASE-CHECKLIST 的 D 节） |
|---|---|---|---|
| 第 1 周 · 第 1 天 | Release v0.1.0；仓库简介、topics、Discussions、social preview；X / LinkedIn | — | Anthropic 插件目录（门户）、claudemarketplaces.com、BehiSecc 列表 |
| 第 1 周 · 第 2–3 天 | Show HN（工作日上午，美东时间）；Reddit 一个板块 | 盯 issue，当天修小 bug | — |
| 第 1 周 · 第 4–5 天 | V2EX 分享创造；小红书图文 | 找 2–3 位同学试用，记录反馈 | — |
| 第 1 周末 | — | v0.1.1：试用反馈里的修复 | — |
| 第 2 周 | 掘金 / 少数派长文（教程式） | 加深一个已有学科包（按试用反馈选，例如数据库的 SQL 和事务题型） | 满 10 星后 travisvn |
| 第 2 周末 | — | v0.2.0 | — |
| 第 3 周 | B 站前后对比视频；Product Hunt（工作日） | 新模板：根据用户反馈选一个（例如复杂度对比图、状态机图） | 满 14 天：hesreallyhim（表单）；≥20 星：heilcheng |
| 第 3 周末 | — | v0.2.1 | — |
| 第 4 周 | 在 Discussions 发「第一个月」小结：用户反馈、改了什么、下一步 | 处理 good first issue 的 PR；整理路线图 | 有真实用户反馈后：VoltAgent 列表 |
| 第 4 周末 | 选一个渠道发小结 | v0.3.0 规划 | — |

## 考试季

期中（约第 8–10 周）和期末（约第 16–18 周）前两周集中发布更新和推广：新学科包、临考路线改进，推广内容用「考前一晚」场景。

## 每周固定动作（约 1 小时）

1. 看 issue、Discussions、各渠道评论，逐条回复。
2. 把反馈分成：bug、新学科、新模板、文档；挑一个最高频的做。
3. 更新 CHANGELOG 和 `docs/PROGRESS.md`。
4. 跑测试和 evals（`python -m unittest discover -s tests`，`python evals/check.py evals/runs/<date>`）。
