---
type: regex
pattern: '复发: ?1 ?· ?commits: ?[0-9a-f]{7}'
target:
  source: file
  path: .sediment/ledger.md
---
