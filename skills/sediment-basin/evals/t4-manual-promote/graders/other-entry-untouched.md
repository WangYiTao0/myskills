---
type: regex
pattern: 'no-print-debug\s*\n- 状态: ?待处理'
target:
  source: file
  path: .sediment/ledger.md
---
