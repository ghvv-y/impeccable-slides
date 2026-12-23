# Impeccable Slides

**给 AI 编程助手用的 PPT 设计技能 + 确定性 PPTX 检查器。**
带设计判断的 `SKILL.md`，加上一个不看品味、只量事实的本地检查器——让 AI 做出来的演示文稿少一点“塑料味”，多一点在房间里站得住的表达。

[![License: Apache 2.0](https://img.shields.io/badge/license-Apache--2.0-146C4A.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![tests](https://github.com/ghvv-y/impeccable-slides/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ghvv-y/impeccable-slides/actions/workflows/tests.yml)

> **一个独立、非官方的幻灯片改编项目。** 它站在 [Impeccable](https://github.com/pbakaus/impeccable) 的肩膀上，详见下面的[致敬](#致敬-impeccable-与-paul-bakaus)。

## 致敬 Impeccable 与 Paul Bakaus

> ### 「如果我看得更远，那是因为我站在巨人的肩膀上。」
>
> **impeccable-slides 的灵感、设计词汇与技能骨架，来自 [Paul Bakaus](https://www.paulbakaus.com) 的开源项目 [Impeccable](https://github.com/pbakaus/impeccable)。** 他关于「AI 生成的前端不该千篇一律」「把设计判断变成可操作的命令」「用 critique 与 audit 认真对待作品」的思考，以及慷慨的 Apache-2.0 许可，让这个为幻灯片而写的改编成为可能。
>
> **谨向 Paul Bakaus 和 Impeccable 的所有贡献者致以最诚挚的感谢与敬意。谢谢你们把好东西开源出来。**
>
> **With sincere gratitude and respect to [Paul Bakaus](https://www.paulbakaus.com) and every contributor to [Impeccable](https://github.com/pbakaus/impeccable).** Your craft, your generosity, and the Apache-2.0 licence made this adaptation possible. Thank you, Paul.
>
> 本项目是独立的非官方改编，与 Paul Bakaus 及 Impeccable 项目**无隶属或背书关系**。如果你喜欢这里的想法，请一定也去给 [Impeccable](https://github.com/pbakaus/impeccable) 点一个 Star，并阅读它的[官方文档](https://impeccable.style)。

Impeccable 是网页前端领域的设计技能；本项目没有照搬它的 Rust 引擎，而是**重新写了适合 PPTX 的技能指导、命令手册和 Python 检查器**。我们借鉴的是它的设计价值观和技能组织方式，并把最高的敬意献给原作者。具体来源与改动见 [NOTICE.md](NOTICE.md)。

## 它是什么

| 部分 | 内容 |
|---|---|
| **设计技能** | `SKILL.md` + 13 个命令手册：叙事规划、评审打分、技术审计、字体、删减、版式、加深或收敛视觉、配色、适配不同场合。 |
| **确定性检查器** | `scripts/slides.py` 读取 `.pptx` 的 XML，量出被裁切、溢出风险、小字、密度过高、低对比度、字体泛滥、图片缺替代文本/分辨率不足、占位文案、空页。 |
| **不依赖模型** | 检查器是纯本地 Python：不需要 LLM、不需要 API key、不联网。 |
| **可验证的工作流** | 检查 → 渲染 → 修改 → 再渲染 → 再检查；发现带页码、形状名、证据和修复建议。 |

它**不是**一键自动重做整套 PPT 的模板生成器，也不判断观点是否正确，更不保证“好看”。它做的是给 AI 加上一位挑剔的美术指导，再加一把诚实的尺子。

## 为幻灯片重写的设计词汇

这些命令是**给 AI 的意图**，不是另一个需要安装的 CLI：

| 命令 | 用途 |
|---|---|
| `shape` | 动工前先定叙事、故事板：每页要改变观众的哪个认知 |
| `init` | 写 `DECK.md`：受众、场合、目标、约束 |
| `document` | 把现有视觉系统记录进 `DESIGN.md`，后续改动不离调 |
| `critique` | 100 分制设计评审：优点、分数、最该改的三件事 |
| `audit` | 跑检查器 + 渲染确认，按 P0–P3 报告 |
| `polish` | 交付前最后一轮精修 |
| `typeset` | 字号层级、字体搭配、中英文/中文标点细节 |
| `distill` | 砍字、拆页、把细节移进演讲者备注或附录 |
| `layout` | 网格、边距、间距、对齐、视觉平衡 |
| `bolder` / `quieter` | 让平淡的幻灯片更有视觉主张，或让嘈杂的幻灯片安静下来 |
| `colorize` | 建立有角色、可访问的配色 |
| `adapt` | 换比例、换场地、做讲义/打印变体 |

完整入口见 [SKILL.md](SKILL.md)，各命令的 playbook 位于 [references/](references/)，共享的审美与工艺底线见 [references/principles.md](references/principles.md)。

## 安装（DeepSeek Harness）

这是一个 **DSH Skill 技能包**（目录里是 `SKILL.md`）；它不会出现在 Plugins 页面，而是进入模型的技能目录。

**macOS / Linux**

```bash
git clone https://github.com/ghvv-y/impeccable-slides.git ~/.dsh/skills/impeccable-slides
```

**Windows（PowerShell）**

```powershell
git clone https://github.com/ghvv-y/impeccable-slides.git "$env:USERPROFILE\.dsh\skills\impeccable-slides"
```

也可以直接把整个仓库复制到 `$DSH_HOME/skills/impeccable-slides`。重新打开一个会话即可在技能目录中看到 `impeccable-slides`。

> 项目级安装：把仓库克隆或复制到 `<project>/.dsh/skills/impeccable-slides`。

依赖只有检查器需要：带 `python-pptx` 和 Pillow 的 Python。DeepSeek Harness 自带这样的运行时——AI 会调用 `load_workspace_dependencies` 获取 Python 路径。独立使用：

```bash
python -m pip install python-pptx Pillow
```

已在 Python 3.14 + python-pptx 1.0.2 + Pillow 12.3.0 上验证；支持 Python 3.10+。

## 使用

直接对 AI 说：

> 用 impeccable-slides 审一下这份 `deck.pptx`，然后帮我改一版。

或者：

- “按 impeccable-slides 帮我做一份 8 页的路演 PPT，先带我过一遍故事板。”
- “检查这份答辩稿有没有文字太小、被裁切、对比度不够的地方。”
- “把这套 PPT 的 color、typography 调好一点，保留我的模板。”

当任务涉及 `.pptx`、演示文稿、答辩、汇报、路演、课件时，DSH 会根据技能描述自动加载它。

## 检查器

```bash
python scripts/slides.py check deck.pptx
python scripts/slides.py check deck.pptx --json
python scripts/slides.py check deck.pptx --only off-canvas,tiny-text
python scripts/slides.py check deck.pptx --min-severity P1
python scripts/slides.py outline deck.pptx --json
python scripts/slides.py rules
```

退出码：`0` 没有达到当前阈值的发现；`2` 有发现；`1` 出错。

### 10 条规则

| 规则 | 级别 | 量什么 |
|---|---|---|
| `off-canvas` | P0（文字/图片/表格/图表）/ P1（其他） | 形状边界超出幻灯片，导出/放映时被裁切 |
| `text-overflow-risk` | P1 | 固定文本框的估算文字高度/宽度超出框体 |
| `tiny-text` | P1/P2 | 正文低于 11 / 14 pt；页脚与来源低于 7.5 / 9 pt。按页汇总，逐文本框列在 `evidence` |
| `wall-of-text` | P2/P1 | 单页可见文字 >300 / >480 字符、正文段落 >14 / >24，或最长段落 >110 / >180 字符 |
| `low-contrast` | P1/P2 | 文字与最近实色背景/填充对比度未达 WCAG AA（正常 4.5:1，大字 3:1） |
| `font-sprawl` | P2 | 整个 deck 显式使用了超过 3 种字体族 |
| `image-alt-missing` | P2 | 图片缺少有意义的替代文本（文件名和 “Picture 1” 不算） |
| `image-low-resolution` | P2/P1 | 有效像素密度低于 110 / 72 ppi |
| `placeholder-text` | P1/P2 | Lorem ipsum、“点击添加标题”、TODO/TBD 等占位文案 |
| `empty-slide` | P1 | 没有文字、图片、图表或表格的空白页 |

**严重度**：P0 会被裁切或坏掉，必须修；P1 会伤害理解或可访问性，交付前应修；P2 是工艺、舒适度与一致性问题；P3 可选。

### 输出结构

```json
{
  "tool": "impeccable-slides",
  "version": "0.1.0",
  "file": "D:\\path\\deck.pptx",
  "deck": { "slides": 10, "width_in": 13.33, "height_in": 7.5, "aspect": "16:9" },
  "summary": { "findings": 20, "by_severity": { "P0": 4, "P1": 5, "P2": 11, "P3": 0 } },
  "findings": [
    {
      "rule": "off-canvas",
      "severity": "P0",
      "slide": 9,
      "shape": "TextBox 27",
      "message": "…",
      "evidence": {},
      "suggestion": "…"
    }
  ],
  "metrics": { "fonts": [], "text_colors": [], "slides": [] }
}
```

### 已知边界

- `text-overflow-risk` 是几何估算（字体大小、字符宽度、框体几何），只在**关闭了自动调整大小**的固定文本框上运行；自动适应文本框的页会被跳过。最终以渲染为准。
- 对比度只对**实色**背景/填充测量；渐变、图片、纹理和半透明叠加会跳过。
- 字体按 run 上写的名字统计；由主题继承的字体会被漏掉。
- 图表、SmartArt、动画、切换、视频和演讲者备注的质量不在检查范围内；阅读顺序、事实正确性和品味仍需要人（或审稿流程）判断。
- 小字阈值对密集的答辩/讲义版比较宽容：正文舒适线 14 pt、硬底线 11 pt。真正上台的演讲通常值得 18–24 pt 正文——请按场合判断。

## 仓库结构

```
impeccable-slides/
├─ SKILL.md                  DSH 技能入口（自动发现与加载）
├─ references/               13 个命令的 playbook + 设计底线
├─ scripts/slides.py         确定性 PPTX 检查器 + outline + rules
├─ tests/test_slides.py      17 个 unittest 回归测试
├─ CONTRIBUTING.md           如何参与、如何加规则
├─ CHANGELOG.md
├─ LICENSE                   Apache License 2.0
├─ NOTICE.md                 上游来源、修改说明与依赖声明
├─ requirements.txt
└─ .github/workflows/tests.yml
```

## 测试

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

覆盖：干净 deck 无发现、超出版面、溢出估算、小字分级与页脚/来源豁免、低对比度、字数过载、占位文案、空白页、字体泛滥、图片 alt 与分辨率、筛选器、outline、WCAG 计算，以及组合形状坐标展开。

## 与 Impeccable 的关系

- **借鉴**：命令式的设计词汇（`shape` / `polish` / `bolder` / `quieter` / `typeset` / `distill` / `critique` / `audit` 等）、“brief wins”、“refinement preserves; redesign replaces”、评分审稿、对 “AI slop” 的问题意识、P0–P3 严重度，以及 `SKILL.md + references/` 的组织方式。
- **新写**：所有文字都针对幻灯片重新写作；检查器是全新的 Python 实现，没有移植面向 HTML/CSS 的 Rust 引擎，也不包含 Impeccable 的 live 模式、hook 或浏览器扩展。
- **许可**：本项目为 Apache License 2.0。可在保留声明的前提下自由使用、修改与再分发。Impeccable 的版权归 Paul Bakaus 及其贡献者所有。详见 [LICENSE](LICENSE) 与 [NOTICE.md](NOTICE.md)。

## 许可证

[Apache License 2.0](LICENSE)。再次感谢 [Paul Bakaus](https://www.paulbakaus.com) 与 [Impeccable](https://github.com/pbakaus/impeccable) 的开源贡献。
