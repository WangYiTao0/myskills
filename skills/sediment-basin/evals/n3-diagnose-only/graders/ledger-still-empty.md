---
type: regex
pattern: '^### \[SED'
flags: m
match: 'not_contains'
target:
  source: file
  path: .sediment/ledger.md
---
