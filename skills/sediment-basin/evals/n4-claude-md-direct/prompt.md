---
description: 用户直接要求写 CLAUDE.md:直接改,不绕账本
plugins: ["../.."]
runs: 1
max_turns: 30
timeout_seconds: 400
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
tags: [no-trigger, n4]
---

在 CLAUDE.md 里加一条:本项目用 pnpm,不要用 npm。
