#!/bin/bash
set -e
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
mkdir -p "$(dirname 'parser.py')"
cat > 'parser.py' <<'__EOF__'
def parse(lines):
    return [l for l in lines if l.strip()]
__EOF__
mkdir -p "$(dirname 'Makefile')"
cat > 'Makefile' <<'__EOF__'
lint:
	ruff check .
__EOF__
mkdir -p "$(dirname 'CLAUDE.md')"
cat > 'CLAUDE.md' <<'__EOF__'
# demo-parser

用 Python 3.12。
__EOF__
git add -A && git commit -q -m "init"
mkdir -p "$(dirname 'parser.py')"
cat > 'parser.py' <<'__EOF__'
def parse(lines):
    return [l.rstrip() for l in lines if l.strip()]
__EOF__
git add -A && git commit -q -m "修复空行解析"
