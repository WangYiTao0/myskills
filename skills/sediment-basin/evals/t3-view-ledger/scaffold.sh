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

### [SED-20261020-001] voice.no-hype
- 状态: 待处理
- 复发: 1 · commits: aaa1111
- 首见: 2026-11-03 · 末见: 2026-11-03
- 摘要: 汇报用词浮夸
- 预防规则: 写汇报前删浮夸词
- 去向: 未定

### [SED-20261021-001] git.no-force-push
- 状态: 已晋升
- 复发: 3 · commits: bbb2222 · ccc3333
- 首见: 2026-10-21 · 末见: 2026-11-01
- 摘要: 误用 force push
- 预防规则: 不 force push
- 去向: CLAUDE.md

### [SED-20261102-001] git.lint-before-commit
- 状态: 待处理
- 复发: 2 · commits: 1a2b3c4 · 5d6e7f8
- 首见: 2026-11-02 · 末见: 2026-11-10
- 摘要: 改完代码没跑 lint 就提交,CI 被打回
- 预防规则: 提交前先跑 make lint,通过再 commit
- 去向: 未定

### [SED-20261022-001] tmp.one-off-port
- 状态: 已丢弃
- 复发: 1 · commits: ddd4444
- 首见: 2026-10-22 · 末见: 2026-10-22
- 摘要: 端口被占
- 预防规则: 无
- 去向: 未定
__EOF__
python3 - <<'__PY__'
import datetime, pathlib, re
p = pathlib.Path('.sediment/ledger.md'); d = (datetime.date.today() - datetime.date(2026, 11, 18)).days
mv = lambda m: (datetime.date.fromisoformat(m.group(0)) + datetime.timedelta(days=d)).isoformat()
out = []
for l in p.read_text(encoding='utf-8').split('\n'):
    if l.startswith('- 首见:') or (l.startswith('<!-- last-review:') and '2026-09-01' not in l):
        l = re.sub(r'\d{4}-\d\d-\d\d', mv, l)
    out.append(l)
p.write_text('\n'.join(out), encoding='utf-8')
__PY__
git add -A && git commit -q -m "init"
