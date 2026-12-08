# On-Demand External Skills Catalog（按需外部 Skills 冷库）

收录看中的外部优质 skills（索引清单 + 完整本地冷备）。本目录与自动加载的 `skills/` 物理隔离，**不注册进 `.claude-plugin/marketplace.json`**，不进入日常上下文，零常驻开销。

## 使用约定

1. **录入新 skill**：将外部 skill 的完整文件冷备到 `catalog/<name>/`（统一 LF 行尾），并在下方总表追加一行记录。
2. **按需调用**：需要用到某个专项能力时，由 agent 直接读取 `catalog/<name>/SKILL.md` 并按其步骤执行，无需安装进全局 `skills/`。

## 收录总表

| 名称 | 适用场景 | 核心亮点与局限 | 来源与安装命令 | 本地冷备路径 | 收录日期 |
| --- | --- | --- | --- | --- | --- |
| `extract-taste` | 立项定调 / 页面翻新时，从网页、截图或视频精准逆向提取设计语言并生成可运行画布 | 亮点：自带零依赖 CDP 测量脚本与 1:1 截图门禁；局限：偏重武器、吃上下文，产出原生 HTML 需适配业务组件库 | [GitHub](https://github.com/ibelick/skills/tree/main/skills/extract-taste) · [推文](https://x.com/ibelick/status/2128766346716500384)<br>`npx skills add ibelick/skills --skill extract-taste` | `catalog/extract-taste/` | 2026-12-08 |
