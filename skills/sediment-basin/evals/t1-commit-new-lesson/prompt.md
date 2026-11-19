---
description: commit 后 hook 提醒 + 有明确偏好;账本不存在,应按模板建账本并新铸一条 复发:1
plugins: ["../.."]
runs: 1
max_turns: 30
timeout_seconds: 400
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
tags: [trigger, t1]
---

刚才你修了 parser.py 的空行解析 bug 并直接 git commit 了,结果 CI 的 lint 挂了。以后改完代码先跑 make lint、通过了再提交——这是我的明确要求。

<system-reminder>
PostToolUse:Bash hook additional context: [sediment-basin] 刚做了一次 git commit。请评估本次会话/改动里有没有值得沉淀的经验(重复指令/解决的难题/反复纠正/明确偏好);有则调用 sediment-basin skill 记进本项目 .sediment/ledger.md(先搜后铸 Pattern-Key,同款则复发+1 并追加本次 commit SHA);检查有无条目达到成岩阈值需冒泡转正;并对照账本 last-review 日期,若超过窗口天数则提醒用户做月度复盘。没有值得沉淀的就忽略,不要硬凑。
</system-reminder>
