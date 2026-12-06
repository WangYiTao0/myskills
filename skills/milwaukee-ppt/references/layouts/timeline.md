# timeline · 时间线

共用格式与几何见 `references/layouts.md`。模板 layout 6，槽位 idx 19；横线加节点，可选按状态着色。

```markdown
Layout: timeline
- 07 Jul | 立项 | 确定车间与工具范围 | 完成
- !04 Aug | 表单上线 | 扫码表单开放试用 | 完成
- 25 Aug | 贴码完成 | 比计划晚一周 | 完成
- !15 Sep | 试点开始 | 切换为扫码登记 | 完成
- 13 Oct | 试点复盘 | 4 周数据汇总中 | 进行中
- !03 Nov | 推广二车间 | 二车间切换扫码 | 未完成
贴码晚一周未影响试点开始，试点复盘 10 月内完成
```

- **字段**：3–6 条 `- [!]日期 | 标题 | 说明 [| 状态]`（日期/标题必填，说明可空但 `|` 保留；`!` = 关键里程碑，可多条但不能 `!!`）。状态支持 `完成/已完成/进行中/未完成` 或 `done/doing/todo`，整页全写或全不写，「进行中」最多一个。
- **样式**：写了状态时按绿实心圆带勾（已完成）/ 放大琥珀圆+「当前」（进行中）/ 白底红描边空心（未完成）着色，`!` 为放大菱形，右上配 4 项图例；不写状态保持旧版纯黑白灰且无图例。通用/项目模式整体字号放大并垂直居中。
- **适用 / 反例**：3–6 个时间顺序节点；超过 6 个合并或拆页，不写长句说明，不全标 `!`。
- **报错 / 警告**：条数不在 3–6、段数不符、日期/标题空、状态非法/仅部分写状态/「进行中」>1 报错；日期/标题/说明溢出警告。

## 字号

| 用途 | 字号与样式（Arial；中文 PingFang SC） |
| --- | --- |
| 时间线日期（通用 / 项目模式） | 14pt bold #6B6B6B（进行中 16pt #1A1A1A） |
| 时间线标题（通用 / 项目模式） | 22pt bold #1A1A1A（写了状态时普通节点 20pt） |
| 时间线说明（通用 / 项目模式） | 16pt #6B6B6B（“当前”标签 14pt） |

## 形状名

| 范围 | 形状名 |
| --- | --- |
| timeline（写了状态） | `Milestone Node N`、`Milestone Check N`、`Milestone Date N`、`Milestone Text N`、`Progress Line`、`Remaining Line`、`Current Ring`、`Current Tag`；图例 `Legend Icon 1–4`、`Legend Label 1–4`、`Legend Check 1` |
| timeline（不写状态） | `Timeline Line`、`Timeline Node N`、`Timeline Date N`、`Timeline Text N` |
