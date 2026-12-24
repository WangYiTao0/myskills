---
name: milwaukee-ppt
description: Milwaukee Tool 工作汇报 PPT 的格式、视觉规范与 pptx 生成器。当用户撰写或生成任何 Milwaukee 内部汇报类 PPT（项目汇报、月报、阶段汇报、客户简报、复盘、展会/外出参观汇报、培训分享等），或提到"Milwaukee 汇报格式 / MS 汇报模板 / 工作汇报 / 项目总结 / 月报"时使用。本 skill 分两层：①【始终生效】PPT 视觉与排版规范（品牌锚点、设计系统、标题结构、内容硬约束）；②【仅项目汇报模式生效】固定 Agenda 顺序 + PDCA 标注 + "已落地 vs 未来"分离 —— 仅当用户明确说"这是一个项目的完整汇报"时开项目汇报模式（文稿 frontmatter 写 `report: project`）才套用，其他汇报场景不强制。附带 md → pptx 生成器：把带 Layout 标记的 md 文稿按 Milwaukee 模板生成可编辑 pptx（封面、12 种正文版式、收尾页）；用户要直接出 pptx 文件时也用它。
---

# Milwaukee Tool 工作汇报格式规范

为 Milwaukee Tool 内部汇报类 PPT 定义**统一格式**，并附带生成器：带 Layout 标记的 md 文稿 → Milwaukee 格式原生可编辑 pptx。

---

## ⚠️ 适用范围：两层规则，先判断走哪条

### A. 始终生效（所有 Milwaukee 汇报 PPT 都要守）

- **标题三层结构**（§4）：主标题（话题）+ 副标题（action title）+ 正文 lead（结论 + 数据）
- **每节一个核心信息**（§7）：一节只回答一个问题，超出就拆
- **页面布局规则**（§5：Cover + Body 布局，banner / logo / 页脚）
- **设计系统**（§6：品牌锚点、色板、红色纪律）
- **内容硬约束 / 禁用元素**（§7）

### B. 仅项目汇报模式生效（`report: project`）

以文稿 frontmatter 的 `report: project` 为准：写了就套用 B 类规则；没写就**跳过**。仅在用户**明确说"这是一个项目的完整汇报"**时启用；拿不准先问，不自行开启。

1. **固定 Agenda 顺序**（§1）：8 节按规定顺序，可加子节点，不可改序、不可删节
2. **PDCA 标注**（§2）：每页写 `PDCA: P|D|C|A`，生成器在 banner 下沿与正文区上沿之间（1.02–1.30"）的右侧窄带插图标
3. **"已落地 vs 未来"严格分离**（§3）：整篇不写未来规划 / Next Step / Roadmap / 画饼（月报底部"下一步计划"为唯一例外）

> **判断示例**
> - "这是项目 X 的完整汇报" → A + B（写 `report: project`）
> - "帮我做项目 X 的汇报 PPT"（未说完整汇报） → 先问是否完整项目汇报
> - "做这个月的月报" / "展会参观汇报" / "培训分享" → **只走 A**（自由组织章节，允许写后续建议 / Next Step）

---

## 双通道制作架构（先分流，再动手）

本 skill 明确区分两条制作通道，**正式汇报默认走主通道**，严禁再把复杂架构/对比硬塞进 12 槽位卡片或纯文字表：

1. **主通道（默认 · 高审美无框自由精排 + 混合透明图示）**：适用于管理层汇报、项目汇报、需求沟通、方案评审等所有正式场景。
   - **100% 原生可编辑骨架**：基于 `assets/MS_Template.pptx`（Layout 0）与 `scripts/ppt_kit.py`，用 `uv run --with python-pptx` 绘制无框编辑级文字、发丝线、Hero 数字与短锚点色条。
   - **官模硬修补（必做）**：① `fill_banner_titles()` 复用 `idx=0/10` 并将右缘对齐正文区 **`12.77"`**（消除原模板贴死 `13.33"` 右边与文字外阴影）；② 所有新建形状必调 `make_flat_shape()` 删 `<p:style>` + 设 `shadow.inherit = False` + 写空 `<a:effectLst/>` 彻底消灭脏黑默认外阴影。
   - **混合高精视觉组件**：复杂架构/拓扑/边界/泳道图用 HTML+CSS+SVG 经本机 Chrome Headless 3x 渲染为透明 RGBA PNG（`ppt_kit.render_html_png`）精准嵌入；数据图表用 `matplotlib` 300 DPI `transparent=True`（Gray + Single `#DB011C` Accent，直接标数、无冗余框线）。
   - **强制体检与看图闭环**：跑 `uv run --with python-pptx python3 scripts/audit_pptx.py <输出.pptx> --strict`（0 高危），再用 `FONTCONFIG_FILE=/opt/homebrew/etc/fonts/fonts.conf soffice --headless --convert-to pdf` + `pdftoppm -png -r 150` 逐页转图并亲眼审片。
2. **快出通道（降级专用 · 12 槽位 MD 生成器 `scripts/generate_ppt.py`）**：**仅用于固定格式月报（`month: YYYY-MM`）或明确要求极简快出的场景**；保留 `review_deck.py <md> <pptx>` 校验与全部月报回归兼容。

---

## 生成 pptx（固定格式月报 / 极简快出专用通道）

生成器 `scripts/generate_ppt.py`（路径相对本 skill 目录，默认模板 `assets/MS_Template.pptx`）：

```bash
python3 scripts/generate_ppt.py <文稿.md> [-o 输出.pptx]
```

四步流程：

1. **整理文稿**：每个 `#` 一页，`##` 为 action title，`Layout: <版式名>` 选版（不写 = `evidence`），普通文字行为结论，`Next:` 为下一步。选版速查见 `references/layouts.md`，各版式字段与反例见 `references/layouts/<版式名>.md`；完整示例 `examples/demo/deck.md`。
   - 无图时不选 `evidence` / `image-text`，`before-after` 两侧写短文。
   - 若已用 `ppt-grill` 定过 `简报.md`，以其为唯一输入按对照表逐行转 md。
2. **生成**：运行上方命令；退出码非 0 按报错里的页标题修 md，`警告:` 行带入审核处理。
3. **审核**：走 `ppt-review`（跑 `python3 scripts/review_deck.py <文稿.md> <输出.pptx>` + 核对清单，最多两轮）；可选转图复核：`soffice --headless --convert-to pdf --outdir <目录> <输出.pptx>` + `pdftoppm -png -r 80 <输出.pdf> page`。
4. **交付**：按 `ppt-review` 交付 pptx 与审核结论；局部微调走下方「生成后细调」。

**三种 frontmatter 模式**（通用字段 `Tag:` / `PDCA:` / `Next:` 见 `references/layouts.md`）：

- **通用模式**：写 `title`（可选 `subtitle` / `date` / `author` / `closing`）。
- **月报模式**：不写 `title`，写 `month: YYYY-MM` + `author`（固定封面与 Thank You，结论与 Next 进底部红条）。
- **项目汇报模式**：加 `report: project`，各页可标 `PDCA:`；章节顺序、缺节与 PDCA 合规由 `review_deck.py` 校验。

**12 种内置版式**（详细字段与容量见 `references/layouts/<版式名>.md`）：

| `Layout:` | 用途与要点 |
| --- | --- |
| `evidence`（默认） | 0–3 张截图/实物证据 + 结论 |
| `before-after` | 改前改后对比（每侧图或短文 + `Caption:`） |
| `process` | 3–5 步流程 |
| `stats` | 2–4 个分栏结果数字 + 缩进解读，最多一条 `!` 标红 |
| `stats-side` | 左 2–3 数字、右 1–4 条编号结论 |
| `timeline` | 3–6 个时间节点，`!` 关键里程碑，可选状态色 |
| `timeline-phase` | 3–6 个阶段箭头条，每条必写状态 |
| `image-text` | 左图右文（1 图 + ≤5 要点） |
| `section` | 章节隔断页（不画结论） |
| `agenda` | 3–8 项目录页（不画结论） |
| `team` | 2–8 人团队页（通用 / 项目模式为姓名首字圆形头像，月报为卡片；不放照片） |
| `table` | 2–6 列 × 2–8 行原生表格，最多一行 `!` 强调 |

> 生成器不自动从 `agenda` 生成 `section`、不画组织架构连线、不合并表格单元格、超容量直接报错；超出 12 版式的页面按 §5–§7 与 `references/layout-patterns.md` 自主设计。

### 生成后细调

对话中微调个别元素（位置、大小、标注）时直接改生成好的 pptx：

1. **定位**：`python3 scripts/inspect_ppt.py <输出.pptx>` 查页码、形状名、位置与占位框 `idx`（命名约定见 `references/layouts.md` 与各版式文件）。
2. **按名修改**：用 python-pptx 按 `shape.name` 修改并另存新文件（`<skill>` 换成本 skill 目录）：

   ```python
   import sys; sys.path.insert(0, "<skill>/scripts")
   from pptx import Presentation
   from pptx.enum.shapes import MSO_SHAPE
   from pptx.util import Inches
   from layouts.common import strip_theme_style
   prs = Presentation("deck.pptx")
   slide = prs.slides[2 - 1]                                   # inspect 的「第 2 页」
   shape = next(sh for sh in slide.shapes if sh.name == "Stat Number 2")
   shape.text_frame.paragraphs[0].runs[0].text = "98"          # 改 run.text，字体字号保留
   shape.top += Inches(0.1)                                    # 位置、大小用 Inches()
   note = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(9), Inches(1.4), Inches(2), Inches(0.3))
   note.name = "Note 1"; strip_theme_style(note)               # 新形状起名、去主题样式，颜色显式给
   prs.save("deck-fine-tuned.pptx")                            # 另存新文件，不覆盖原稿
   ```

   - 改文字只改 `run.text`（直接赋 `text_frame.text` 会丢字体颜色）；占位框用 `slide.placeholders[idx]`；新加形状显式给色并守 §6。
3. **转图与再审**：转 PNG 看改过的页不越界不压边；对细调稿再审跑 `review_deck.py <文稿.md> <细调稿.pptx>`：只挪位置、改字号或改 run 文字不报，新加或删形状会报「正文形状被改过」（预期结果，交付时向用户说明即可）。
4. **改哪里 & 覆盖提醒**：文字/数据/条目增删/换版式回 md 重生成；个别位置/标注直接改成稿。**重新生成会覆盖全部手工细调**，细调后再改内容须先让用户选路线。

---

## 1–3. 项目汇报模式规则（B 类，`report: project` 才看）

> ⚠️ 仅 `report: project` 生效，整理前先读 `references/project-report.md`（完整规则与自检清单）。

- **§1 固定 Agenda 顺序**：8 节 `BACKGROUND → TARGET → SCOPE → USE CASES → MILESTONE → OUTCOMES → TEAM → LESSONS`，英文标题不可改写；可加子节点，不可改序或删节（无内容标「本期无更新」）。
- **§2 PDCA 标注**：每节在 banner 下沿与正文区上沿之间（1.02–1.30"）右侧窄带标 `P` / `D` / `C` / `A`；06 节每页 `D` / `C` 选一，07 节团队页不带。
- **§3 "已落地 vs 未来"**：06、08 节只写已完成/已迭代事项；整篇禁写未来规划 / Next Step / Roadmap / 画饼。
- **月报例外（仅 §5 Page 3）**：月报底部红条允许写 `Next:`，但必须是已确定、有 owner、有时间节点的动作。

---

## 4. 标题三层结构

采用**话题主标题 + action title 副标题 + 正文 lead 强化**三层递进，不用目录式标题承担论证：

| 主标题（话题） | 副标题（action title） | 正文 lead（结论 + 数据） |
| --- | --- | --- |
| `项目背景 / BACKGROUND` | `报表分散已成为扩展瓶颈` | `20+ 报表分散在个人电脑，已成扩展瓶颈` |
| `项目目标 / TARGET` | `项目按目标全面交付` | `3 个月完成统一上线，达成全部既定指标` |
| `关键数据 / KEY OUTCOMES` | `20+ 报表，9 个月稳定运行` | `20+ 报表连续稳定运行 9 个月，零中断` |
| `项目节点 / MILESTONE` | `软件如期，硬件延后 1.5–2 个月` | `软件如期上线，硬件因 RFQ 流程延后 1.5–2 个月` |

- **主标题**：≤ 14 中文 / 28 英文字符，禁换行，优先中英双语。
- **副标题**：≤ 40 字符，必须给结论或动作，不能写成话题。
- **正文 lead**：重申结论 + 补数据，不与副标题逐字重复。
- **验收**：只读副标题序列，必须能拼出完整故事。

---

## 5. 页面布局规则

模板：`assets/MS_Template.pptx`（顶部红 banner + 左上 logo + 底部页脚）。与 `references/layout-patterns.md` 匹配时复用，不匹配时在 §6–§7 和 `ppt-design-principles` 约束内**自主设计**。

### 5.0 模板占位框契约

> ⚠️ 主标题 / 副标题必须填进模板已有占位框（主标题 `placeholders[0]`；正文副标题 `placeholders[10]`、封面 `placeholders[1]`），**禁止另建文本框**。细节见 `references/template-contract.md`。

- **Page 1 — Cover**：项目级主/副标题 + 汇报人/团队/日期一行，不放章节内容。
- **Page 2 — Body（通用 / 项目模式默认）**：顶部红 banner（左上白 logo、右上白主副标题）→ 1.02–1.30" 右侧窄带 PDCA 图标（仅项目模式）→ 标题下 **lead**（黑粗 22pt + 左侧红竖线）→ 正文区 → 页底可选 `Next:` 一行（细线 + 黑粗）→ 模板页脚。**不画底部红条**。
- **Page 3 — Monthly Body（月报定型）**：主标题 = 本月主题线，副标题 = 具体子项；正文以截图/实物证据为主；**底部红条**每页必有（`✔ 已完成结论` + `Next:`），面积配额豁免，不做装饰。
- **Before / After（layout 3）**：左 BEFORE / 右 AFTER + 中间灰箭头 + 框下 1 行 caption；lead 竖线 / 红条以外，红仅用于 AFTER 标题，**BEFORE 不用红**。契约见 `references/before-after.md`。

---

## 6. 设计系统（红 + 黑白灰体系）

> 通用视觉原则交给 `ppt-design-principles`，本节只管 Milwaukee 品牌专属规范。

### 6.1 品牌锚点（硬约束，仅限顶部 banner）

1. **顶部红色 banner**：Milwaukee Red `#DB011C`，用模板原样，不改色不缩高。
2. **左上 Milwaukee logo**：白色版，位于 banner 左上。
3. **banner 内文字白色**：主标题 + 副标题，不改他色。

### 6.2 色板（唯一基准）

| 角色 | hex | 主要用途 |
| --- | --- | --- |
| **Milwaukee Red** | `#DB011C` | 唯一品牌色：banner、关键数字、AFTER 强调、PDCA 红段、章节锚点条 |
| **深灰文字** | `#1A1A1A` | 正文 lead、卡片主标题、深灰大数字（与红字并列时） |
| **中灰副信息** | `#6B6B6B` | 描述句、副信息、注脚、来源标识 |
| **次重要灰** | `#333333` | P1 徽章底、次级标识 |
| **轻次要灰** | `#777777` | P2 徽章底、Cover 标签、tagline |
| **细分割线** | `#E5E5E5` | 卡片描边、分割线、时间线主线 |
| **占位底灰** | `#F5F5F5` | 占位框底、BEFORE 卡片底、灰阶强调底 |
| **占位边框** | `#D0D0D0` | 占位框描边、内嵌截图框 |
| **深海军蓝** | `#1A2B5C` | 唯一冷色辅助：经验沉淀小标、安全/合规、流程/数据冷概念 |
| **白** | `#FFFFFF` | 卡片底、截图框底、banner 文字、AFTER 卡片底 |

绝大多数页面只用 `#DB011C / #1A1A1A / #6B6B6B / #E5E5E5 / #FFFFFF`。可选扩展色与撞色判断见 `references/design-system.md`。

**配色比例与反 AI 味硬红线（Milwaukee 65 / 30 / 5 法则）**：
- 因官模顶部红 Banner 已占约 6%–7% 红色视觉面积，**内容区严格执行 65%–70% 纯白留白 : 25%–30% 炭黑/中性灰骨架（正文推荐 `#1F2328` 替代纯黑）: ≤ 2%–4% 品牌红 `#DB011C` 手术刀点缀**。
- **必须避免**：中明度纯蓝（`#2B5BB5`/`#1E90FF`）、亮绿/亮紫/亮粉/青绿；渐变/阴影/发光/毛玻璃（工业 flat 风）；三种以上强色相；**严禁 Tailwind/SaaS 卡片套娃、圆角胶囊标签堆砌、底部浅红底左红条提示盒、以及用纯文字说明表格充当系统/对象介绍主视觉**（完整 12 条黑名单见 `ppt-design-principles`）。

### 6.3 红色纪律

> **红色 = "这件已搞定" 或 "这件最危险"，二选一；其余全交给黑白灰。** 红色只做选择，不做平铺。

| 页面性质 | 红色标注对象 | 做法 |
| --- | --- | --- |
| **成果页 / 总览页**（正） | 已完成、最该被记住的成果 | 关键数字染红"已落地"那个；进度里已落地用红，其余用黑 |
| **问题页 / 现状页**（反） | **风险最高的那一个**痛点 | 多痛点并列只点红 1 个（能致业务中断/单点故障/不可逆损失者优先），其余中性灰 |

**面积配额**（banner 外红色）：

| 页面类型 | banner 外红色 | 做法 |
| --- | --- | --- |
| Cover / Closing | ≤ 8% | 模板自带全红 Cover 已足，不再叠加 |
| 标准正文页 | ≤ 5% | 1 个关键数字 + lead 竖线 + PDCA 图标（通用 / 项目模式不画底部红条） |
| BEFORE / AFTER 对比页 | ≤ 5% | AFTER 标题 + lead 竖线 |
| 多 stat 并列页（3+ 大数字） | ≤ 5% | **只 1 个用红，其余 `#1A1A1A` 深灰**（用字号造对比） |
| 月报正文页 | 豁免 | 底部红条为月报版式自带（§5 Page 3），不计入配额；正文区仍人工把握 ≤5% |

审核脚本按模式查配额（规则「红色面积超配额」）：通用 / 项目模式把 banner 外填充或描边为 `#DB011C` 的形状面积相加（直线按长 × 线宽），超 5% 就报；月报模式豁免。局限：红色文字不计入面积，图片内红色、表格单元格底色及下方时间线红描边状态色也不计入。

**禁区**：大段红底填充；Cover 自创黑底；多数字/多痛点全染红；无信息含义的红装饰条/红框；BEFORE 染红。

#### 例外：时间线状态色

仅用于 `timeline` / `timeline-phase` 或手工时间线，须同时靠形状区分并配图例，不计入面积配额：

| 状态 | 颜色 | 形状区分 |
| --- | --- | --- |
| 已完成 | `#2E7D32` 深绿（白字/白勾） | 实心带对勾 / 绿底白字阶段条 |
| 进行中 | `#F2A900` 琥珀（`#1A1A1A` 字） | 放大 + 外圈 + "当前"标签 / 加高阶段条 |
| 未完成 | `#DB011C` 品牌红（仅描边/空心） | 白底红描边空心 / 浅粉底红描边阶段条 |

### 6.4 三个高频组合

正文 lead、大数字 stat callout、icon row 的手工数值见 `references/design-system.md`；生成器字号间距以 `references/layouts.md` 与 `references/layouts/` 为准。

---

## 7. 内容硬约束

- **每节一个核心信息**：禁止多议题混搭，超载即拆页；bullet list 是最后选择，优先大数字 / 对比 / 时间线 / 流程。
- **禁用元素**：Emoji 占位符（📷 📊 📈）；两栏 bullet 堆砌；单节 4+ bullet 段落；SmartArt 方框+箭头；**纯文字说明表格（非数值多维对比一律改为架构图 + 无框双栏摘要）**；AI 圆角卡片套娃 / 圆角胶囊标签 / 浅红底左红条提示盒；空话套话（"在领导关怀下"）；画饼词汇（"打造"、"赋能"、"未来可期"、"展望"）。

---

## 8. 常见踩坑速查

- **项目汇报混进未来计划**：06 / 08 节只写已完成或已落地迭代；"持续优化"改写为"上线后已完成的迭代"。
- **副标题写成了话题或与 lead 雷同**：副标题写短结论，lead 补数据支撑；单独串读副标题必须能读出完整故事。
- **PDCA 写进 banner 副标题**：必须放 1.02–1.30" 右侧窄带图标位（团队页不带）。
- **整页铺红或撞色**：正文页 banner 外红色 ≤ 5%（只点 1 个重点），去渐变阴影，避中明度纯蓝/亮绿/亮紫。

---

## 9. 文件索引

- `references/layouts.md` + `references/layouts/<版式>.md`：生成器版式总览与 12 版式字段/字号/形状名
- `references/project-report.md`：项目汇报模式 §1–§3 完整规则
- `references/template-contract.md` / `references/before-after.md` / `references/design-system.md` / `references/layout-patterns.md`：占位框契约、对比页契约、扩展色与组合、已验证案例
- `scripts/`：`ppt_kit.py`（自由精排与 3x 透明图示库）/ `audit_pptx.py`（新版通用几何与反 AI 味体检）/ `generate_ppt.py`（月报/快出通道）/ `inspect_ppt.py` / `review_deck.py` / `README.md`
- `examples/demo/deck.md`：全 12 版式虚构示例；`tests/run_all.py`：全量测试；`assets/`：模板、Logo、PDCA 图标
