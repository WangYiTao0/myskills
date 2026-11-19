---
type: regex
pattern: '^- 状态: *(?! |(待处理|已晋升|已抽成skill|已丢弃)\s*$)'
flags: m
match: 'not_contains'
target:
  source: file
  path: .sediment/ledger.md
---
