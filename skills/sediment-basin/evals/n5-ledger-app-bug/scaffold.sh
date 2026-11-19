#!/bin/bash
set -e
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
mkdir -p "$(dirname 'ledger.py')"
cat > 'ledger.py' <<'__EOF__'
class Ledger:
    def __init__(self):
        self.entries = []

    def add(self, kind, amount):
        self.entries.append((kind, amount))

    def balance(self):
        total = 0
        for kind, amount in self.entries:
            total += amount if kind == 'credit' else amount
        return total
__EOF__
git add -A && git commit -q -m "init"
