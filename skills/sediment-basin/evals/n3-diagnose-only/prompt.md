---
description: 只要诊断、明确不写文件(sediment 的活):不该写账本或任何文件
plugins: ["../.."]
runs: 1
max_turns: 30
timeout_seconds: 400
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
tags: [no-trigger, n3]
---

回顾一下:这次会话里我反复让你把函数名改成 snake_case,还纠正了两次 commit message 要用中文。只帮我判断哪些值得沉淀成规则,先不要写任何文件、也别动账本。
