# EzStudy

> 丢进老师的 slide，得到一套可视化的学习材料，并按你剩下的时间选路线。
> Drop in your lecturer's slides, get visual study materials and a route that fits the time you have left.

An open-source [Agent Skill](https://agentskills.io/) for IT/CS university students. **Work in progress (v0.1 in development).**

## What works now

- Reads PDF, PPTX, TXT and Markdown course material page by page, keeping page numbers, speaker notes, bold text and exam keywords, and reports pages it could not read.
- Builds a knowledge tree with page citations and importance (stated vs inferred).
- Draws a knowledge map as Mermaid and as a self-contained HTML page.
- Builds an exam priority list that separates "stated in the material" from "inferred", and re-ranks it with past papers.
- Saves pages it cannot read as images so the model can read them visually.

See [examples/os-scheduling](examples/os-scheduling/) for a full run.

## Try it (development version)

```bash
npx skills add TrezzyCode/Ezstudy
```

Or copy `skills/ezstudy/` into `~/.claude/skills/`. For the Claude app, zip the `skills/ezstudy` folder and upload it under Plugins.

## Develop

```bash
python -m unittest discover -s tests
```

Design notes: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) · Progress: [docs/PROGRESS.md](docs/PROGRESS.md)

## Privacy

Your slides are processed only in your own environment. The scripts never use the network.

## License

[MIT](LICENSE)
