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
mkdir -p "$(dirname '.sediment/ledger.md')"
cat > '.sediment/ledger.md' <<'__EOF__'
<!-- sediment-basin ledger · 每项目一份 · 由 sediment-basin skill 维护 -->
<!-- config: 复发阈值=3 跨commit阈值=2 窗口天数=30 -->
<!-- last-review: 2026-11-01 -->

# 沉积账本

本项目累积的经验条目。每条一个小块,可直接翻看。够格转正的会冒泡问你。
__EOF__
mkdir -p "$(dirname 'README.md')"
cat > 'README.md' <<'__EOF__'
teh parser
__EOF__
git add -A && git commit -q -m "init"
mkdir -p "$(dirname 'README.md')"
cat > 'README.md' <<'__EOF__'
the parser
__EOF__
git add -A && git commit -q -m "README 错字"
