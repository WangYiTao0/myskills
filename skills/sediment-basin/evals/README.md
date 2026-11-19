# sediment-basin 评测

10 条用例（t1–t5 该触发，n1–n5 不该触发），`python3 evals/gen_cases.py <插件根目录>` 重新生成。
跑法：`claude plugin eval . --scaffold --trust-plugin --allow-tools Bash Write Edit --no-publish`（默认带 / 不带两臂）。

## 2026-11-18 结果与局限（审查后补记）

- 带 skill 明显更好的只有：账本不存在时按模板新建（t1）、手动转正与状态值（t4）、看账本排序（t3）、复盘（t5）。
- **t2 / n2 的「带不带一样」不能证明对应段落是 no-op**：commit 类用例的 prompt 里带了 hook 提醒原文，原文本身就写了先搜后铸、冒泡、复盘提醒、别硬凑，不带 skill 的那臂也拿到了同样指令。所以精简时这些规则压短保留，没删。
- n2（改错字）各轮 Skill 都没被调用，「别硬凑」那段实际没测到。
- 待补：让 skill 必然触发的 n2 变体；不经 hook、用户直接说「记进账本」的用例。
- 每条每臂只跑 2 次，只看方向。
- 账本日期由 scaffold 平移到运行当天（锚定 2026-11-18），t5 的 `last-review: 2026-09-01` 是故意的过期标记。
