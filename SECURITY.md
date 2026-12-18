# Security policy

EzStudy is an Agent Skill: a set of instructions (`SKILL.md`, `references/`) plus small Python scripts that run in the user's own environment (Claude Code, Cowork, the Claude apps' code execution, or the API's code execution tool). This page says what the scripts do with your files, what they can run, and how to report a problem.

## Supported versions

Only the latest release and the `main` branch get security fixes while the project is pre-1.0.

## What the scripts do

| Area | Behaviour |
|---|---|
| Network | No script opens a network connection. They use the Python standard library only and never import `urllib`, `http` or `socket` for requests. |
| Headless Chrome (PDF export) | Started with `--headless`, `--no-pdf-header-footer` and background networking turned off (`--disable-background-networking --disable-component-update --disable-sync --disable-default-apps --metrics-recording-only --no-default-browser-check`), on a local file. |
| mermaid-cli (optional) | Runs locally if it is already installed. EzStudy never installs it and never sends diagrams to an online renderer. |
| Your material | Read from the paths you give; outputs are written next to them or to `--out` / `--out-dir`. Nothing is uploaded, cached elsewhere or kept between sessions. |
| HTML pages | Single files with inline CSS and JS and no external requests. Material text is embedded as JSON with `<`, `>` and `&` escaped and shown with `textContent`, so text in your slides cannot run as HTML or script. Links in exported documents are kept only for `http(s):` targets. |
| Code tracing (`code_trace.py`) | **Runs the Python code you give it.** See below. |

## Running code: `code_trace.py`

`code_trace.py` exists to show how *study code* runs line by line, so it executes that code:

- in a separate process (`python -I`, isolated mode: no user site-packages, no `PYTHON*` environment variables, current directory not on `sys.path`);
- with a 10-second time limit and a cap of 300 recorded lines.

This is **not a sandbox**. The traced code has the same file and network access as any program you run yourself. Only trace code you would be willing to run directly: examples from your course, or snippets you wrote. The skill's instructions tell the model to trace only code the user gave for study, and never code fetched from elsewhere.

## Privacy promise

- Course material is processed only in the environment the skill runs in.
- The skill's instructions tell the model not to paste your material into other services and not to suggest uploading it.
- Outputs should not keep personal data (student numbers, names on slides). If you share an output publicly, check it first.

Where the model itself runs (for example claude.ai) is governed by that product's own data policy, not by this project.

## Reporting a vulnerability

Please **do not open a public issue** for a security problem.

Report it privately through GitHub: **Security → Report a vulnerability** on [TrezzyCode/Ezstudy](https://github.com/TrezzyCode/Ezstudy/security/advisories/new). Include what you ran, what happened, and the smallest input that shows it.

You should get a first reply within 7 days. Fixes are released as a patch version and credited in `CHANGELOG.md` unless you ask not to be named.

In scope: a script making network requests, material text executing in a generated HTML page, a generated file containing data it should not, the skill instructions leading the model to upload material or to do graded work. Out of scope: the behaviour of Claude products themselves, and code you chose to trace with `code_trace.py`.

---

## 安全说明（中文摘要）

- 脚本只用 Python 标准库，**不联网**；导出 PDF 时的无头 Chrome 关闭了后台联网；Mermaid 只用本地已安装的 mermaid-cli，不上传到在线渲染器。
- 生成的 HTML 是单文件、无外部请求；材料里的文字经过转义并用 `textContent` 显示，不会被当成代码执行。
- `code_trace.py` **会实际运行你给的 Python 代码**（独立进程、隔离模式、10 秒超时），但这**不是沙箱**：只跟踪你愿意自己直接运行的学习代码。
- 发现安全问题请走 GitHub 私密报告（仓库 Security → Report a vulnerability），不要发公开 issue。
