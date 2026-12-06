# agenda · Agenda 目录页

共用格式与几何见 `references/layouts.md`。模板 layout 0（inspect 靠 `Agenda Number 1` 认出 agenda）。

```markdown
# 目录 / AGENDA
## 分四部分汇报，试点数据集中在第三部分
Layout: agenda
01 | 项目目标 | TARGET
02 | 实施范围 | SCOPE
03 | 试点推进 | PILOT
04 | 下一步 | NEXT STEPS
```

- **字段与容量**：3–8 行 `编号 | 中文名 | 英文名`（三段必填、编号不重复；上限同 section：编号 ≤3 字、中文 ≤12 字、英文 ≤40 字符）。
- **结构**：3–4 条单列、5–8 条两列，纯黑白灰不高亮。**不放结论**（写普通文字或 `Next:` 报错）；`Tag:` 可用；副标题写汇报重点而非「目录」。与每章 `section` 编号和章节名逐字对应。
- **适用 / 反例**：适用于 3 章以上汇报；少于 3 章不必做目录，不把结论数字塞进目录。
- **报错 / 审核**：条数/段数/字数超限、编号重复、写了结论或 `Next:` 均报错；审核不报「缺结论行」、不计入页数，仍查「目录式副标题」与项目模式「章节顺序」。

## 形状名

| 范围 | 形状名 |
| --- | --- |
| agenda | `Agenda Number N`（章节编号；`Agenda Number 1` 为 inspect 标记）、`Agenda Rule N`（竖线）、`Agenda Name N`（中文名）、`Agenda English N`（英文名） |
