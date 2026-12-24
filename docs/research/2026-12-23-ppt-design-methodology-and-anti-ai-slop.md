# 商业演示设计方法论、反 AI 味规范与 Milwaukee 混合工程管线研究报告

> **版本**：2026-12-23 正本  
> **适用范围**：`milwaukee-ppt`、`ppt-design-principles`、`ppt-review` 与专职代理 `ppt-designer` / `ppt-reviewer`  
> **核心结论**：拒绝「Tailwind/SaaS 网页卡片模板味」，升级为 **「编辑级无框商业排版（Editorial Slide Craft）+ 原生可编辑 `python-pptx` 主骨架 + Chrome Headless 3x 透明图示 / matplotlib 300 DPI 无噪图表 + `audit_pptx.py` 体检 + 强制看图闭环」**。

---

## 一、资深人类商业演示方法论基石

### 1.1 四部经典著作与 MBB 咨询硬规则

1. ***Slide:ology*（Nancy Duarte）—— 扫读媒介与信号噪声比**
   - **3 秒扫读测试**：幻灯片是 *Glance Media*（扫读媒介），观众须在 **≤ 3 秒**内看懂核心关系与唯一重点。
   - **信号噪声比（SNR）**：每个像素必须传递信号；装饰线、多余边框、无意义小图标、默认外阴影全是噪声。
   - **五类逻辑 → 图形映射**：Flow（流程/泳道）、Structure（架构/边界隔离）、Cluster（无框空间亲密性分群）、Radiate（辐射中枢）、Pictorial/Data（真图特写与无噪数据图）。
2. ***Presentation Zen*（Garr Reynolds）—— 反 Slidument 与留白即结构**
   - 严禁把 Word 说明贴进 PPT；正文精炼为名词短语或动宾短句（单条 ≤ 18–20 汉字）。
   - **单页唯一主角（One Hero Per Slide）**：每页只允许 1 个视觉中心，绝不让 4 个同等权重元素互相抢戏。
3. ***Storytelling with Data*（Cole Nussbaumer Knaflic）—— 前注意引导与图表去噪**
   - **Gray + Single Accent**：背景信息全部退为中性灰阶，仅对 1–2 个核心洞察使用品牌强调色 `#DB011C`。
   - 删除顶部/右侧外框、无意义网格线、3D/渐变与冗余图例，改用**直接标注（Direct Labeling）**。
4. ***The Non-Designer's Design Book*（Robin Williams）—— C.R.A.P. 量化标准**
   - **Contrast**：Action Title 20–24pt Bold、模块标题 13.5–16pt Bold、正文 11–13pt Regular、Hero 数字 48–60pt Bold。要么一样，要么截然不同。
   - **Repetition**：全套共享统一字体家族、字阶、栅格、色彩比例与页眉页脚。
   - **Alignment**：12 列/6 列隐形栅格，正文一律左对齐，单页垂直对齐轴线 ≤ 3 条。
   - **Proximity**：组内距 ≤ 组间距 × 0.45，靠距离而非画框分组。
5. **MBB（McKinsey / BCG / Bain）表达法**
   - **Action Title**：每页副标题必为完整判断句；抽齐所有页副标题连读应直接构成 1 分钟高管摘要。
   - **非对称证据排版**：60%–70% 面积给 Exhibit（架构图/泳道图/数据图），30%–40% 给高管洞察。
   - **留白底线**：内容安全区有效留白 ≥ 25%–35%。

### 1.2 国内头部实战派六条底层铁律

1. **排版先于配色（黑白灰骨架过关法）**：先用纯黑白灰 + 字号字重 + 对齐 + 留白跑通层级与动线，再注入点缀色。
2. **去框化编辑级排版（Frameless Editorial Layout）**：摒弃「白底 + 灰边框 + 圆角 + 阴影」卡片，改用留白隔离、0.5–0.75pt 极细发丝线、0.35–0.5" 短锚点色条与无框浅灰大逻辑域（禁嵌套套娃）。
3. **预设视觉动线与 6 大高频构图**：非对称 65:35、上下架构分层、瑞士双栏发丝线对照、Hero 指标 + 泳道/图表、Z 型动线、极简过场页。
4. **线性文字 → 二维视觉翻译**：双系统分工与安全边界 → 内网边界隔离架构图；多步骤演进 → 上下对比泳道图；多指标 → 1 个 Hero 大数字 + 轻量辅助指标。
5. **色彩三步法与 65/30/5 黄金比例**：选行业色系 → 定低疲劳色值（正文炭黑 `#1F2328` 替代纯黑 `#000000`，次级中灰 `#59606B`）→ 严格配比（**65%–70% 留白辅色 : 25%–30% 炭灰主色 : 2%–5% 品牌红点缀**；因 Milwaukee 官模顶部红 Banner 已占 ~6–7%，内容区红色须严控在 **≤ 2%–4%**）。
6. **多页节奏变化**：相邻两页版式骨架重复率 = 0%，高密度架构/数据页与轻量聚焦页交替推进。

---

## 二、《AI 味黑名单（Anti-AI-Slop Taxonomy）》12 条红线

| # | AI 味特征 | 人类设计总监级替代写法 | 量化门禁 |
| --- | --- | --- | --- |
| 01 | **圆角卡片套娃**（大卡片套小卡片） | 去框化直接落白底，靠对齐、留白与 0.5pt 发丝线分层 | 嵌套框层数 = 0 |
| 02 | **「白框 + 灰边框 + 顶部 3px 彩色条」三件套** | 去掉四周边框，仅保留左上角 0.35"–0.5" 短锚点色条 | 禁全封闭灰框+通栏色条卡片 |
| 03 | **圆角胶囊标签（Pill Badges）堆砌** | 融入结构短语，或用 `·` / `\|` 排成一行 10–11pt 中灰元数据 | 单页胶囊标签 = 0 |
| 04 | **左上角「浅色小方框 + 居中线性图标」装饰** | 删除无信息增量的装饰图标，用大号序号 `01/02` 或把表达力集中在主架构图 | 禁要点配装饰方框小图标 |
| 05 | **底部「浅红底 + 左红粗条」提示盒** | 无底色底部编辑结论栏（顶部 0.5pt 细灰线 + 短红标/加粗词） | 禁底部浅红底左红条提示盒 |
| 06 | **用纯文字灰线表格介绍系统/对象** | 架构/边界示意图 + 下方零边框双栏精炼摘要 | 禁纯文字说明大表充当主视觉 |
| 07 | **每页等宽对称盒子（50/50 或 33/33/33）** | 非对称 38:62、30:70 或「上 55% 主图 + 下 45% 无框栏」 | 禁连续两页等宽均分结构 |
| 08 | **无视觉焦点（All-Equal Weight）** | 强制设定 1 个视觉锚点（Hero 数字/核心主图/唯一红线），字号跨度 ≥ 2.5 倍 | 须通过 3 秒扫读测试 |
| 09 | **整套 Deck 节奏复读机** | 架构图页、非对称泳道页、Hero+图表页、极简结论页轮换 | 相邻 2 页版式重复率 = 0% |
| 10 | **目录式空洞标题（Topic Title）** | 100% 改为 Action Title（完整判断句） | 副标题禁纯名词短语 |
| 11 | **滥用渐变、柔光投影、玻璃拟态、3D 廉价插画** | 工业极简纯平（Flat Editorial），彻底清除 `p:style` 默认阴影 | 阴影数 = 0；非必要渐变 = 0 |
| 12 | **伪高密度文字墙** | 每条 ≤ 18–22 字，「4 字加粗维度词 + 中灰事实」双层微结构 | 单段 ≤ 2 行，绝无孤字尾行 |

---

## 三、Milwaukee 官模 `MS_Template.pptx` 技术深坑与硬修补

基于直接解析官模 OOXML（16:9 `13.3333" × 7.5"`，顶部红 Banner `Y: 0–1.00"`，底部页脚 `Y: 7.25"–7.50"`）：

1. **深坑 1 · 标题占位框右侧贴边与文字自带阴影**：
   - `idx=0` / `idx=10` 原坐标右缘落于 `13.3294"`（距画布边缘仅 0.3px），且 `lstStyle` 硬编码了文字 `<a:outerShdw>`。
   - **修补**：复用 `slide.placeholders[0]` / `[10]`，将右缘收敛对齐正文栅格 **`12.77"`**，清除 `lstStyle` 中 `a:outerShdw`，显式写入纯白 `#FFFFFF` 与空 `<a:effectLst/>`。
2. **深坑 2 · `theme1.xml` 默认 `p:style` 脏黑外阴影**：
   - `theme1.xml` 的 `effectStyleLst` 全部自带黑色外阴影；`add_shape()` 默认写入 `<p:style>` 引用 `effectRef`。
   - **修补**：所有新建形状必调用 `make_flat_shape()`——删除 `<p:style>`、设 `shadow.inherit = False`、并在 `p:spPr` 写入空 `<a:effectLst/>`。
3. **深坑 3 · Mac Homebrew LibreOffice 中文渲染**：
   - macOS 上 Homebrew `soffice` 默认 fontconfig 未扫系统 CJK 字体，直跑会丢失中文或出方框。
   - **修补**：`a:ea` 使用 `Hiragino Sans GB`（Windows 自动平滑回退微软雅黑），并按 OOXML `rPr` 规范顺序写入 `solidFill → effectLst → latin → ea → cs`；转 PDF 时显式传入 `FONTCONFIG_FILE=/opt/homebrew/etc/fonts/fonts.conf`。

---

## 四、2025–2026 双通道混合制作管线与新版体检机制

### 4.1 双通道分流

- **主通道（默认 · 高审美自由精排混合管线）**：适用于所有管理层汇报、项目汇报、需求沟通、方案评审。
  - **层 A（100% 原生可编辑）**：基于 `MS_Template.pptx` Layout 0 与 `scripts/ppt_kit.py`，用 `uv run --with python-pptx` 绘制无框编辑级文字、发丝线、Hero 数字与短锚标。
  - **层 B（高精透明视觉组件）**：复杂架构/拓扑/泳道图用 HTML+CSS+SVG 经本机 Chrome Headless（`--force-device-scale-factor=3 --default-background-color=00000000`）渲染为 3x Retina RGBA 透明 PNG 精准嵌入；数据图表用 `matplotlib` 300 DPI `transparent=True` 出图。
- **快出通道（降级专用 · 旧 12 槽位 MD 生成器 `generate_ppt.py`）**：仅用于固定格式月报（`month: YYYY-MM`）或明确要求极简快出的低复杂度场景；保留原有 29 个回归测试与 `review_deck.py <md> <pptx>` 100% 兼容。

### 4.2 新版通用体检（`scripts/audit_pptx.py`）与强制看图闭环

- **废除**在主通道惩罚自由精排的 `正文形状被改过` 规则。
- **新增硬门禁**：越界/压 Banner/压页脚（P0）、顶部标题右贴边（P1）、残留 `p:style`/`outerShdw` 默认阴影（P1）、正文贴边（P1）、容器感知元素重叠（P1）、文字溢出估算（P1）、Banner 外红色面积 > 5%（P1）、最小字号 < 10pt（P1）、疑似 AI 4+ 等宽卡片墙/嵌套套娃框（P1）、纯文字说明大表（P1）。
- **强制看图闭环**：每次出稿必跑 `audit_pptx.py --strict` + `FONTCONFIG_FILE=/opt/homebrew/etc/fonts/fonts.conf soffice --headless --convert-to pdf` + `pdftoppm -png -r 150`，由独立只读 `ppt-reviewer` 逐页亲眼看图审片（P0/P1 一票否决，≤ 2 轮闭环）。
