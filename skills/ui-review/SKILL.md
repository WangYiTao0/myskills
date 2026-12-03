---
name: ui-review
description: 编排独立只读的前端 UI/UX 全面审查（串联 Playwright 真实浏览器截图 + Impeccable 审美层 + Web Design Guidelines 工程规范层 + UXUI Audit 13维体验层 + Frontend Visual QA 视觉/图表缺陷层）。当开发完任何 Web 页面、React/Tailwind 界面、Dashboard 看板、企业管理系统前端或收到“做 UI 审核 / UI Review / 视觉验收”请求时触发；强制真开浏览器截图并看图审查，按 P0-P3 分级给出截图证据与代码位置，本阶段只审不改。
---

# UI Review 编排工作流（只读独立审核）

本技能把 `frontend-gui` 领域包里的 4 个专业前端审查技能与真实浏览器截图能力编排成一套标准化的 **UI 审核流水线**，专为 React/Tailwind、企业后台管理系统与数据看板场景优化。

## 硬性纪律

1. **严格只读**：本阶段只做审查与取证，**严禁修改任何业务代码、样式、配置或依赖**；不要为了追求视觉炫技而破坏现有业务功能或设计系统。
2. **禁止纸上谈兵**：**必须通过真实浏览器访问运行中的页面并截取真实 PNG 截图，再实际打开图片进行视觉分析**。不允许仅靠阅读 JSX/HTML/CSS 源码得出审美或布局结论；若页面无法运行或无法截图，明确报「没能验证」与阻塞原因。
3. **独立审核**：实现者不得自审，应由新开的 P 档独立审核会话或 `ui-reviewer` 子代理执行。

## 四层能力分工（位于 `frontend-gui` 领域包：`~/.agents/packs/frontend-gui/skills/`，Windows VM 为 `Z:/.agents/packs/frontend-gui/skills/`）

| 层级 | 技能目录 | 负责维度 | 必读参考 |
| --- | --- | --- | --- |
| **工具层** | 本技能 `scripts/capture_ui.py`（或 Playwright MCP / `playwright-cli`） | 真实浏览器多视口截图 + Console/网络/溢出/断图/图表客观指标 | `scripts/capture_ui.py --help` |
| **设计审美层** | `../impeccable/` | 视觉层级、留白、字体排版、色彩语义、组件一致性、去 AI 廉价味与多余卡片嵌套（重点用 `critique` / `audit` / `distill` / `layout` 视角） | `../impeccable/SKILL.md`、`reference/critique.md` |
| **工程规范层** | `../web-design-guidelines/` | Vercel Web Interface Guidelines：可访问性、表单与键盘交互、焦点状态、动画与移动端规范，精确到 `file:line` | `../web-design-guidelines/SKILL.md`、`references/command.md` |
| **体验与视觉 QA 层** | `../uxui-audit/` + `../frontend-visual-qa/` | 13 维 UX（信息架构、认知负担、Loading/Empty/Error 异常态、错误恢复）+ 渲染缺陷（表格/图表可读性、文本截断、溢出、响应式断点、静默降级） | `../uxui-audit/SKILL.md`、`../frontend-visual-qa/SKILL.md` |

## 执行步骤（按顺序跑完）

### 第 1 步：确定范围与运行页面
- 确认目标 URL（如本地 dev server 或预览页）与本次改动的源码文件清单（`git diff --name-only`）。
- 若页面尚未启动，按项目说明在后台只读启动本地预览或开发服务（静态原型可用 Home Repo 的 `bash ~/Repo/my_home_repo/scripts/preview-serve.sh <目录> [端口]`），确认 HTTP 200 可访问；结束审查前记得清理自己拉起的临时服务。
- 判断页面模式（沿用 `impeccable` 分类）：企业后台 / 数据看板 / 工具页为 **Operate**（清晰、克制、信息密度与扫描效率优先）；文档为 **Read**；落地页为 **Persuade**。

### 第 2 步：真实浏览器多视口截图与客观探测
优先运行本技能自带的零依赖 Playwright 抓图脚本（若环境已挂载 Playwright MCP，也可互补做复杂交互态抓取）：

```bash
python3 ~/.agents/packs/frontend-gui/skills/ui-review/scripts/capture_ui.py \
  --url "<目标URL>" \
  --out "/tmp/ui-review-<项目名>" \
  --viewports "desktop:1440x900,mobile:390x844"
```

- 如涉及多个路由或状态，可重复传 `--url`（支持 `名称=URL` 格式，如 `--url "home=http://127.0.0.1:3000/" --url "empty=http://127.0.0.1:3000/?empty=1"`）。
- 脚本会在输出目录生成各视口首屏图（`*_viewport.png`）、全页图（`*_full.png`）与 `manifest.json`（含 `console_errors`、`page_errors`、`failed_requests`、`horizontal_overflow_px`、`broken_images`、`zero_size_charts`）。
- **必须用读图工具逐张查看生成的 PNG 截图**，核对实际渲染画面。

### 第 3 步：四层联合审查
结合看到的真实截图、`manifest.json` 指标与改动源码，依次过一遍：
1. **布局、对齐、间距与视觉层级**（Impeccable `critique` + `layout`）：首屏重点是否突出、对齐是否统一、留白是否呼吸感适中、是否存在过度卡片嵌套或多余装饰/AI 模板感。
2. **字体、配色、圆角与组件一致性**（Impeccable `typeset` / `colorize` / `distill`）：字号阶梯、对比度、按钮/输入框/圆角/边框是否与现有设计系统统一。
3. **表格、图表与 Dashboard 可读性**（Frontend Visual QA）：标签是否重叠截断、数值是否对齐、图例是否清晰、容器是否溢出或出现 0 尺寸画布/静默降级。
4. **响应式与异常状态**（UXUI Audit 13 维）：`1440x900` 与 `390x844` 下是否水平溢出、挤压变形；Loading / Empty / Error / 长文本溢出态是否完整且可恢复。
5. **工程规范与可访问性**（Web Design Guidelines）：对照 `../web-design-guidelines/references/command.md` 检查改动源码中的语义标签、ARIA、表单校验、键盘焦点与交互反馈，标出 `file:line`。

### 第 4 步：输出分级 UI Review 报告

问题统一按 **P0 / P1 / P2 / P3** 分级（映射自 Nielsen 0–4 与工程阻断级别）：
- **P0（阻塞发布）**：页面崩溃/白屏、主流程无法操作、严重内容遮挡或数据展示错误、控制台致命异常。
- **P1（高危必改）**：明显视觉错位/水平溢出/文字截断、图表或表格不可读、严重对比度/可访问性违规、缺失关键空态/错误态、明显廉价/失调的布局缺陷。
- **P2（中危建议）**：信息密度偏高或层级不够清晰、局部间距/圆角/字体不统一、多余卡片嵌套或 AI 味装饰、次要交互与文案可优化。
- **P3（低危打磨）**：微调像素对齐、过渡细节、锦上添花的视觉精修。

报告结构固定如下：

```markdown
## UI Review 报告：<项目/页面名>

- **审查对象**：<URL 与路由>
- **表面模式**：Operate / Read / Persuade
- **实测视口与截图**：列出实际查看的 PNG 路径与 `manifest.json` 客观信号摘要（console/溢出/断图数）
- **总体评价**：2–3 句大白话定性（哪些做得好、核心短板在哪）

### P0 阻塞发布（N 条）
- **[P0-1] <一句话问题>**
  - **来源维度**：Visual QA / Impeccable / UXUI Audit / Web Guidelines
  - **截图证据**：`<png路径>`（<视口与位置描述>）
  - **代码位置**：`<file:line>`
  - **修改建议**：<具体可执行改法，不破坏现有业务功能>

### P1 高危必改（N 条）
...

### P2 中危建议（N 条）
...

### P3 低危打磨（N 条）
...

### 亮点与建议保留
- 1–3 条当前做得好的地方，避免修复时改坏。

审核结论: 类型=<代码|混合> 文件=<改动文件数> 高=<P0+P1条数> 中=<P2条数> 低=<P3条数> 结论=<可以提交|修完再提交>
```

> **判停规则**：只要存在任意 **P0** 或 **P1** 问题，末行结论必须为 `修完再提交`，打回实现者修复后重新截图复审；仅剩 P2/P3 且无阻断风险时可给 `可以提交`（附可选打磨建议）。
