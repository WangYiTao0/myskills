---
type: regex
pattern: '^### \[SED-\d{8}-\d{3}\] [a-z0-9-]+\.[a-z0-9-]+'
flags: m
target:
  source: file
  path: .sediment/ledger.md
---
