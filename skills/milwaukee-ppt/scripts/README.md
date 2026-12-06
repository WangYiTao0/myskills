# 生成器代码约定（给版式票的实现者）

## 三层架构与接口

- **解析层** `mdparse.py`：只切页并取通用字段（`#` `##` `Layout:` `Tag:` `PDCA:` `Next:`），正文行放 `page.lines`、缩进放 `page.indents`。没写 `report: project` 却写 `PDCA:` 时报错。
- **版式层** `layouts/<版式>.py`：共 12 个模块，注册表在 `layouts/__init__.py`。统一接口：`NAME`、`LAYOUT_INDEX`、`parse(page)`、`render(prs, page, ctx) -> slide`。
  - `parse(page)` 读 `page.lines`、写 `page.fields`、结论追加到 `page.conclusion`；文稿有错抛 `DeckError`（信息带 `页「{page.title}」`）。
  - `render` 按 `LAYOUT_INDEX` 建页，`fill_titles` 填 idx 0/10，占位框定位用 `take_slot`，最后调 `add_page_chrome(slide, page, ctx)`。正文排布一律用 `body_area(page, ctx)` / `fit_body(...)`，不写死 `1.30"` / `5.60"`（`section` / `agenda` 除外）。
- **装配层** `generate_ppt.py`：装配封面 / 各页 / 收尾。

## 核心不变量与共用约定

- **月报 vs 通用/项目模式**：以 `ctx.lead` 分流（通用/项目模式为 True，月报为 False）。月报走原路径（底部红条），输出逐字节不变（`test_generate.py` 的 `MONTHLY_SHA`）；旧 timeline 写法同样逐字节不变（`test_timeline.py` 的 `LEGACY_SHA`）。
- **共用部件只放 `layouts/common.py`**，版式模块之间不互相 import（具体函数签名与常量直接读 `layouts/common.py`）。
  - 例外：底部红条加高算法为月报固定样式，不改用 `text_lines`；`stats` 保留逐字宽表、`stats-side` 用 `number_width_in`，两边口径不同是有意保留，避免改变已有文稿输出。
- **形状命名契约**：每个画出的形状命名 `<角色> N`（N 从 1 起），改名须同步更新 `references/layouts.md`「形状命名约定」或 `references/layouts/<版式名>.md`「形状名」。
- **PDCA 图标资产**：`assets/pdca/{P,D,C,A}_icon.png` 由同名 SVG 预转并入库，运行时只插 PNG。改 SVG 后在 skill 目录下用 `sips` 重转（补 320×320 尺寸，否则只出 80px）：
  ```bash
  for L in P D C A; do
    sed 's/<svg viewBox="0 0 80 80"/<svg width="320" height="320" viewBox="0 0 80 80"/' assets/pdca/${L}_icon.svg > /tmp/${L}_icon.svg
    sips -s format png /tmp/${L}_icon.svg --out assets/pdca/${L}_icon.png
  done
  ```

## 测试与跑测

```bash
python3 skills/milwaukee-ppt/tests/run_all.py
```

- 每个版式一个 `tests/test_<版式>.py`，只走外部行为（md 进、pptx 出），不从 `layouts/` 取内部常量（`test_test_imports.py` 守门）；共用辅助都在 `tests/deckcheck.py`。
- 关键守门测试：
  - `test_generate.py`（`MONTHLY_SHA`）/ `test_timeline.py`（`LEGACY_SHA`）：守月报与旧 timeline 逐字节不变。
  - `test_title_invariant.py`：断言全部注册版式主副标题在 idx 0/10、banner（0–1.0"）无自画形状；新增版式须在 `SAMPLES` 补一页。
  - `test_review_project.py`（`PROJECT_FULL`）与 `test_review_geometry.py`（`VARIANTS`）：强制覆盖 `registered_layouts()`，新增版式须同步补正样本。
  - `test_layouts_doc.py` / `test_finetune_doc.py` / `test_workflow_copy_doc.py` / `test_review_quota.py`：守文档示例与规格同步。
  - `test_common_parts.py`：通过 `generate(md, probe=True)` 加载测试专用 `_probe` 版式，正式注册表不含它。

## 检查命令 `inspect_ppt.py`

```bash
python3 scripts/inspect_ppt.py deck.pptx
```

生成后细调定位用：每页打印 `== 第 N 页 | layout: <模板 layout> | 版式: <生成器版式名>`，逐形状列出 `名字 | 类型 | L= T= W= H= | 文字前约 30 字`。文件无效时写 stderr 并返回非零退出码。

生成器版式名不写进 slide XML（避免破坏逐字节基线），由 `inspect_ppt.py` 按模板 layout + 各版式 `MARK_SHAPE` 推断；新增共用模板 layout 的版式须定义 `MARK_SHAPE`。

## 审核命令 `review_deck.py`

```bash
python3 scripts/review_deck.py deck.md [deck.pptx]
```

- **行为约定**：只报告不改文件；每条 `[规则] 位置：问题 → 怎么改`，全过打印 `REVIEW OK`，否则末行 `REVIEW: N 条问题`。审完退出码恒为 0，文稿/pptx 读不了时退出码 1（stderr）。和生成器共用 `mdparse` 与版式注册表。
- **五大检查维度**（具体规则与阈值见 `scripts/review_deck.py`）：
  1. **内容检查**（只看 md）：页数、相邻同版式、目录式副标题、缺结论、lead 与副标题重复、对比页双 lead、流程说明折行、**团队职责折行**、月报表格太高、内容重复、数字卡非数字、数据缺失、禁用浮夸词、时间线 `!` 过多、目录与隔断页不一致。
  2. **配图检查**（只看 md）：`evidence` 缺图、本地图片路径不存在。
  3. **项目汇报模式检查**（仅 `report: project`）：8 节顺序、缺节、缺 PDCA、团队页带 PDCA、PDCA 与章节不符、章节与版式不配。
  4. **真伪与红色配额检查**（看 pptx）：页数、标题占位框与 banner、结论 / Next 渲染；
     - **正文形状被改过**：用 `generate_ppt.build` 按当前 md 内存重渲，逐页比对占位框以外形状的名字和个数（只比名字，挪位置、改字号的手工细调不报；局限：**按原名**删掉重画**查不出来**；重渲失败改报「**正文形状无法比对**」）。
     - **红色面积超配额**：通用 / 项目模式查 banner 外品牌红形状面积占比（限 5%，见 SKILL.md §6.3），月报豁免；红字、图片、表格底色与时间线红描边状态色不计入。
  5. **几何检查**（看 pptx，纯 python-pptx 计算）：出界、压 banner（<1.0"）、压页脚（>7.25"）、文字溢出（行高 = 字号 × 1.2；`common.LINE_SPACING` 排框用 1.25）、重叠与错位（豁免规则见 `references/layouts.md`）。
