---
name: sediment-basin
description: "[已停用归档] 已被 pa-memory 的 HIM 隐式意图矿工替代，仅保留历史查阅，不再触发记账与转正。"
---

> **[已停用归档]** 本技能已被 `pa-memory` 的 HIM 隐式意图矿工替代，仅保留历史查阅与追溯，不再触发记账与转正。各业务仓既有 `.sediment/ledger.md` 历史账本文件保持原样不删除。

# 经验账本 · Sediment Basin（已停用归档）

sediment 只诊断、不写文件;本 skill 负责落库:经验堆进账本、按 Pattern-Key 去重计数,够格才转正进 CLAUDE.md。

## 账本

每个项目根目录一份 `.sediment/ledger.md`。没有就按 [assets/ledger-template.md](assets/ledger-template.md) 新建(`last-review` 填当天)。头部 config 行是阈值,用户可改:

```
<!-- config: 复发阈值=3 跨commit阈值=2 窗口天数=30 -->
<!-- last-review: YYYY-MM-DD -->
```

## 记一条经验(先搜后铸)

值得记的只有四类:重复指令 / 解决的难题 / 反复纠正 / 明确偏好。**没有就跳过,别硬凑**——改错字这类一次性小事不进账本。

1. 先 `grep -n "^### " .sediment/ledger.md` 看现有键,判断有没有语义同款(说法不同也算同款)。
2. 命中 → `复发` +1、commits 追加本次 SHA、刷新 `末见`。不要另铸近义键,否则复发永远攒不到阈值。
3. 没命中 → 新建一条,`复发: 1`,记 `首见`/`末见`(当天)和本次 commit SHA。Pattern-Key 用 `域.slug`(如 `git.lint-before-commit`)。

```markdown
### [SED-YYYYMMDD-XXX] 域.slug
- 状态: 待处理
- 复发: 2 · commits: a1b2c3 · d4e5f6
- 首见: 2026-07-01 · 末见: 2026-07-05
- 摘要: 一句话:这条经验是什么
- 预防规则: 一句"下次该怎么做"的短句(转正时直接抄进 CLAUDE.md)
- 去向: CLAUDE.md | skill | 未定
```

`状态` 只用四个值:`待处理` / `已晋升` / `已抽成skill` / `已丢弃`,不要自造(如"已转正""待转正")。已处理的条目不再冒泡;判定一次性、不会再犯的标 `已丢弃`。

## 转正

够格 = 三条同时满足(数字读 config):`复发` ≥ 复发阈值;commits 里不同 SHA ≥ 跨commit阈值;首见与末见都在窗口天数内。

- **自动够格**:记账时某条刚越过阈值 → 在回复里问人:"`域.slug` 成岩了(复发N/跨M commit/窗口内),转正吗?" **人点头之前不写 CLAUDE.md**,哪怕用户刚表达过偏好——偏好先记账本。
- **手动放行**:用户说"这条转正",不必等阈值,直接转。

转正 = 把 `预防规则` 那句写进**目标项目自己的 CLAUDE.md**(短句,不搬长文),条目 `状态` 改 `已晋升`、`去向` 填 CLAUDE.md。若这条跨项目通用,改为用 `mattpocock-skills:writing-for-agents`(或 `anthropic-skills:skill-creator`)起草一个可复用 skill,`状态` 改 `已抽成skill`。

## 看账本

用户说"看账本"时只读不改,渲染速览表(状态 / Pattern-Key / 复发 / 跨commit / 末见 / 摘要):`待处理` 里离阈值最近的排最前,已处理的排最后。

## 月度复盘

记账时若当天距 `last-review` 超过窗口天数,提醒用户复盘。复盘时合并语义重复的近义键(复发相加、commits 合并,被并的那条删掉或标 `已丢弃`),检查有无够格条目,最后把 `last-review` 改成当天。
