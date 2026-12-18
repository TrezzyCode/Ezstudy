# 品牌与演示 · Brand and demo

## Logo（`logo.svg`、`logo-wordmark.png`）

- 造型：圆角方块里三个节点、两条边，是一张最小的「知识地图」。两个蓝色节点是前置知识，下方橙色节点是要攻克的高优先级知识点，箭头方向即「先学」。
- 配色与生成的学习材料一致（Notion 风格的暖灰底 + 一蓝一橙），不另起一套颜色：
  - 背景 `#f6f5f4`，线条 `#a39e98`
  - 蓝（中优先级 / 强调）`#0b6bcb` / `#eef5fc`
  - 橙（高优先级）`#b54708` / `#fdf1e7`
- 字标：Inter 粗体，字距略收紧；中文场景用思源黑体 / Noto Sans CJK。
- 小尺寸（16–32 px）只用图形部分。

## 社交分享图（`social-preview.png`，1280×640）

- 左：logo、英文一句话卖点、中文一句话、三条路线标签（临考路线用橙色，因为它是首推）。
- 右：两张真实输出截图（速记表、快速排序步骤页），不是示意图。
- 上传位置：GitHub 仓库 Settings → General → Social preview。

## 演示 GIF（`../images/demo.gif`，17.5 秒，800 px 宽）

用 `demo-source.html` 按时间逐帧渲染（`demo-record.js`，Playwright），再用 ffmpeg 合成：

```bash
cd docs/brand && mkdir -p frames && node demo-record.js
ffmpeg -framerate 10 -i frames/f%04d.png \
  -vf "scale=800:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=bayer:bayer_scale=4" \
  ../images/demo.gif
```

GIF 里的画面全部来自 `examples/dsa-cram/` 的真实输出；对话框是示意，表示用户在 Claude 里说的话和 Skill 的回复。

### 录屏脚本（每一步展示什么）

| 时间 | 画面 | 要让观众看到 |
|---|---|---|
| 0–3 s | 学生拖入 `dsa-sorting-graphs.pdf`，输入「明早考试，今晚 4 小时」 | 输入只是老师的 slide + 一句话 |
| 3–7 s | 回复：读了 15 页、考点信号在哪几页、13 个知识点都带页码；三条路线卡片，临考被选中 | 自动诊断、按时间选路线、页码可追溯 |
| 7–11 s | 知识地图 | 一眼看出章节结构和优先级（橙 = 高） |
| 11–14 s | 快速排序步骤页 | 步骤是实际运行算法得到的，用的是课程约定（Lomuto，p.5） |
| 14–17.5 s | 一页 A4 速记表 + 「导出 PDF 还是 Word？」 | 最后拿到能打印的成品 |

如果要录真实操作（Claude 桌面版 / claude.ai），按同样的 5 段录，每段不超过 4 秒，总长控制在 20 秒内；用浅色主题，窗口 1280×720，录完裁成 960×540 再转 GIF。
