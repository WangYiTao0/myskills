# timeline-phase · 阶段条

共用格式与几何见 `references/layouts.md`。模板 layout 6，槽位 idx 19；横向箭头段表达阶段推进。

```markdown
Layout: timeline-phase
- Jul | 立项 | 确定车间与工具范围 | 完成
- Aug | 准备 | 表单上线、全部贴码 | 完成
- !Sep | 试点 | 试点车间切换扫码 | 完成
- Oct | 复盘 | 4 周数据汇总中 | 进行中
- !Nov | 推广 | 第二个车间切换扫码 | 未完成
复盘结论 10 月底前提交
```

- **字段与样式**：3–6 条 `- [!]日期 | 标题 | 说明 | 状态`（说明可空，**每条必写状态**，`!` = 关键里程碑黑色菱形）。已完成绿底白字、进行中加高琥珀底深字、未完成浅粉底红描边，右上角固定 4 项图例。
- **适用 / 反例**：3–6 个连续阶段且已定状态，段内标题要短（6 段约 7 汉字）；离散事件或未定状态改 `timeline`。
- **报错 / 警告**：条数不在 3–6、缺日期/标题/状态、状态非法或「进行中」>1 报错；标题/日期/说明溢出警告。

## 形状名

| 范围 | 形状名 |
| --- | --- |
| timeline-phase | `Phase Segment N`（箭头段）、`Phase Date N`、`Phase Stem N`、`Phase Marker N`、`Phase Key Label N`（关键里程碑）、`Phase Text N`；图例 `Legend Icon 1–4`、`Legend Label 1–4` |
