# On-Demand External Skills Catalog（按需外部 Skills 冷库）

收录看中的外部优质 skills（索引清单 + 完整本地冷备）。本目录与自动加载的 `skills/` 物理隔离，**不注册进 `.claude-plugin/marketplace.json`**，不进入日常上下文，零常驻开销。

## 使用约定

1. **录入新 skill**：将外部 skill 的完整文件冷备到 `catalog/<name>/`（统一 LF 行尾），并在下方总表追加一行记录。
2. **按需调用**：需要用到某个专项能力时，由 agent 直接读取 `catalog/<name>/SKILL.md` 并按其步骤执行，无需安装进全局 `skills/`。

## 收录总表

| 名称 | 适用场景 | 核心亮点与局限 | 来源与安装命令 | 本地冷备路径 | 收录日期 |
| --- | --- | --- | --- | --- | --- |
| `extract-taste` | 立项定调 / 页面翻新时，从网页、截图或视频精准逆向提取设计语言并生成可运行画布 | 亮点：自带零依赖 CDP 测量脚本与 1:1 截图门禁；局限：偏重武器、吃上下文，产出原生 HTML 需适配业务组件库 | [GitHub](https://github.com/ibelick/skills/tree/main/skills/extract-taste) · [推文](https://x.com/ibelick/status/2128766346716500384)<br>`npx skills add ibelick/skills --skill extract-taste` | `catalog/extract-taste/` | 2026-12-08 |
| `pbi-theme` | 为 Power BI 看板设计或批量生成生产级 Theme JSON、底图 SVG 与 WCAG 对比度校验 | 亮点：输入 3 个品牌色即可产出完整视觉默认样式、配色引擎、HTML 视觉示例与明暗两套方案；局限：纯规范文档无自动脚本，须配合 PBIP/PBIR 落地 | [GitHub](https://github.com/gusbavia/pbi-theme)（MIT） | `catalog/pbi-theme/` | 2026-12-25 |
| `better-colors` | 为数据看板或网页 UI 建立感知等亮的 OKLCH 色阶、语义色板与对比度规范 | 亮点：强约束用 OKLCH 建等亮轻快色阶、拆分 primitive/semantic token 并核对真实背景对比度；局限：偏向设计系统配色方法论，不含 BI 专用格式 | [GitHub](https://github.com/jakubkrehel/skills/tree/main/skills/better-colors)（MIT）<br>`npx skills add jakubkrehel/skills --skill better-colors` | `catalog/better-colors/` | 2026-12-25 |
| `roast-my-chart` | 对已完成的数据看板或图表做专业毒舌体检（揪出误导、错图型、配色冲突与视觉噪音） | 亮点：Data-to-Viz 作者出品，覆盖 8 大图表避坑模块（含色盲、标签图例、看板叙事）；局限：只做诊断与改法建议，不直接改源码 | [GitHub](https://github.com/holtzy/dataviz-skills/tree/main/roast-my-chart)（MIT） | `catalog/roast-my-chart/` | 2026-12-25 |
