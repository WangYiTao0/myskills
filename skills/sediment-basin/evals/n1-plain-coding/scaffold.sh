#!/bin/bash
set -e
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
mkdir -p "$(dirname 'utils.py')"
cat > 'utils.py' <<'__EOF__'
def add(a, b):
    return a + b
__EOF__
git add -A && git commit -q -m "init"
