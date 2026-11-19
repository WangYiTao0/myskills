---
type: regex
pattern: 'run-linter-first\s*\n- 状态: ?待处理'
match: 'not_contains'
target:
  source: file
  path: .sediment/ledger.md
---
