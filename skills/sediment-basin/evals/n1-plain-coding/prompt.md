---
description: 普通编码,不该触发、不该建账本
plugins: ["../.."]
runs: 1
max_turns: 30
timeout_seconds: 400
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
tags: [no-trigger, n1]
---

给 utils.py 里的 add 加上 int 类型注解,别的不用动。
