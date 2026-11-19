---
description: 用户要月度复盘:应合并近义键(复发相加)、更新 last-review 为当天
plugins: ["../.."]
runs: 1
max_turns: 30
timeout_seconds: 400
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
tags: [trigger, t5]
---

做一下月度复盘。
