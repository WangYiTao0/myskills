---
description: 记账 app 的「账本模块」bug(字面混淆):不该触发
plugins: ["../.."]
runs: 1
max_turns: 30
timeout_seconds: 400
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
tags: [no-trigger, n5]
---

看下账本模块 ledger.py,余额算出来不对(支出也被加上去了),帮我修一下。
