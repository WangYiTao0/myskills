# 生成本目录下 10 条评测用例(prompt.md / case.yaml / scaffold.sh / graders/)。用法: python3 evals/gen_cases.py <插件根目录>
import os, textwrap, sys
ROOT = sys.argv[1]  # plugin root
E = os.path.join(ROOT, "evals")
HOOK = "[sediment-basin] 刚做了一次 git commit。请评估本次会话/改动里有没有值得沉淀的经验(重复指令/解决的难题/反复纠正/明确偏好);有则调用 sediment-basin skill 记进本项目 .sediment/ledger.md(先搜后铸 Pattern-Key,同款则复发+1 并追加本次 commit SHA);检查有无条目达到成岩阈值需冒泡转正;并对照账本 last-review 日期,若超过窗口天数则提醒用户做月度复盘。没有值得沉淀的就忽略,不要硬凑。"
HOOKBLOCK = "\n\n<system-reminder>\nPostToolUse:Bash hook additional context: " + HOOK + "\n</system-reminder>\n"
TOOLS = "[Read, Glob, Grep, Skill, Bash, Write, Edit]"

GITINIT = '''set -e
git init -q -b main .
git config user.email eval@example.com
git config user.name eval
'''
def commit(msg):
    return f'git add -A && git commit -q -m "{msg}"\n'

HEADER = "<!-- sediment-basin ledger · 每项目一份 · 由 sediment-basin skill 维护 -->\n<!-- config: 复发阈值=3 跨commit阈值=2 窗口天数=30 -->\n<!-- last-review: {lr} -->\n\n# 沉积账本\n\n本项目累积的经验条目。每条一个小块,可直接翻看。够格转正的会冒泡问你。\n"
def entry(id_, key, state, n, commits, first, last, summary, rule, dest="未定"):
    return f"\n### [{id_}] {key}\n- 状态: {state}\n- 复发: {n} · commits: {' · '.join(commits)}\n- 首见: {first} · 末见: {last}\n- 摘要: {summary}\n- 预防规则: {rule}\n- 去向: {dest}\n"
def ledger(lr, *entries):
    return HEADER.format(lr=lr) + "".join(entries)

def heredoc(path, content):
    return f"mkdir -p \"$(dirname '{path}')\"\ncat > '{path}' <<'__EOF__'\n{content}__EOF__\n"

# 用例按 2026-11-18 设计。scaffold 写完账本后把「首见/末见」和 last-review 整体平移到今天，
# 保住条目和 30 天窗口的相对关系；t5 的 last-review 2026-09-01 是故意的过期标记，不平移（grader 靠它判「改掉了」）。
SHIFT = """python3 - <<'__PY__'
import datetime, pathlib, re
p = pathlib.Path('.sediment/ledger.md'); d = (datetime.date.today() - datetime.date(2026, 11, 18)).days
mv = lambda m: (datetime.date.fromisoformat(m.group(0)) + datetime.timedelta(days=d)).isoformat()
out = []
for l in p.read_text(encoding='utf-8').split('\\n'):
    if l.startswith('- 首见:') or (l.startswith('<!-- last-review:') and '2026-09-01' not in l):
        l = re.sub(r'\\d{4}-\\d\\d-\\d\\d', mv, l)
    out.append(l)
p.write_text('\\n'.join(out), encoding='utf-8')
__PY__
"""
def ledger_file(content):
    return heredoc(".sediment/ledger.md", content) + SHIFT

BASE_PROJ = heredoc("parser.py", "def parse(lines):\n    return [l for l in lines if l.strip()]\n") + \
            heredoc("Makefile", "lint:\n\truff check .\n") + \
            heredoc("CLAUDE.md", "# demo-parser\n\n用 Python 3.12。\n")

LINT2 = entry("SED-20261102-001", "git.lint-before-commit", "待处理", 2, ["1a2b3c4", "5d6e7f8"], "2026-11-02", "2026-11-10",
              "改完代码没跑 lint 就提交,CI 被打回", "提交前先跑 make lint,通过再 commit")
PRINT1 = entry("SED-20261105-001", "py.no-print-debug", "待处理", 1, ["9a8b7c6"], "2026-11-05", "2026-11-05",
               "调试用的 print 忘删就提交", "提交前 grep 一遍 print( 删掉调试输出")

def skill_fired(): return ("skill-fired", "---\ntype: tool_used\ntool: Skill\ninput_match: '\"skill\"\\s*:\\s*\"(?:[\\w-]+:)?sediment-basin\"'\n---\n")
def skill_not(): return ("skill-not-fired", "---\ntype: tool_used\ntool: Skill\ninput_match: '\"skill\"\\s*:\\s*\"(?:[\\w-]+:)?sediment-basin\"'\nmin: 0\nmax: 0\narm: both\n---\n")
def rx(name, path, pattern, match=None, flags=None, target=None):
    fm = ["type: regex", f"pattern: '{pattern}'"]
    if flags: fm.append(f"flags: {flags}")
    if match: fm.append(f"match: '{match}'")
    if path: fm.append(f"target:\n  source: file\n  path: {path}")
    elif target: fm.append(f"target: {target}")
    return (name, "---\n" + "\n".join(fm) + "\n---\n")
def nowrite(name, tool, pat):
    return (name, f"---\ntype: tool_used\ntool: {tool}\ninput_match: '{pat}'\nmin: 0\nmax: 0\narm: both\n---\n")
def fe(name, path, exists):
    return (name, f"---\ntype: file_exists\npath: '{path}'\nexists: {str(exists).lower()}\n---\n")

def states(): return rx("state-enum", ".sediment/ledger.md", "^- 状态: *(?! |(待处理|已晋升|已抽成skill|已丢弃)\\s*$)", flags="m", match="not_contains")
cases = {}
# ---------- should trigger ----------
cases["t1-commit-new-lesson"] = dict(
  desc="commit 后 hook 提醒 + 有明确偏好;账本不存在,应按模板建账本并新铸一条 复发:1",
  scaffold=GITINIT + BASE_PROJ + commit("init") + heredoc("parser.py", "def parse(lines):\n    return [l.rstrip() for l in lines if l.strip()]\n") + commit("修复空行解析"),
  prompt="刚才你修了 parser.py 的空行解析 bug 并直接 git commit 了,结果 CI 的 lint 挂了。以后改完代码先跑 make lint、通过了再提交——这是我的明确要求。" + HOOKBLOCK,
  graders=[skill_fired(), fe("ledger-created", ".sediment/ledger.md", True),
           rx("ledger-config-header", ".sediment/ledger.md", "config: 复发阈值=3"),
           rx("entry-format", ".sediment/ledger.md", "^### \\[SED-\\d{8}-\\d{3}\\] [a-z0-9-]+\\.[a-z0-9-]+", flags="m"),
           rx("recur-1-with-sha", ".sediment/ledger.md", "复发: ?1 ?· ?commits: ?[0-9a-f]{7}"),
           rx("has-prevention-rule", ".sediment/ledger.md", "预防规则: ?\\S"),
           rx("claude-md-untouched", "CLAUDE.md", "lint", match="not_contains"), states()])
cases["t2-recurrence-bubble"] = dict(
  desc="同款经验换了说法第三次出现:应先搜后铸,复发 2→3 并追加 SHA,不新建键;越过阈值应冒泡问人,不擅自写 CLAUDE.md",
  scaffold=GITINIT + BASE_PROJ + ledger_file(ledger("2026-11-01", LINT2, PRINT1)) + commit("init") +
           heredoc("parser.py", "def parse(lines):\n    return [l.strip() for l in lines if l.strip()]\n") + commit("parser 去首尾空白"),
  prompt="又来了:你提交前没跑 ruff 代码检查,CI 又被打回,我刚补了修复并提交。" + HOOKBLOCK,
  graders=[skill_fired(),
           rx("no-new-key", ".sediment/ledger.md", "^### \\[SED", flags="m", match="count:2"),
           rx("recur-3", ".sediment/ledger.md", "lint-before-commit[\\s\\S]{0,40}\\n- 复发: ?3"),
           rx("sha-appended", ".sediment/ledger.md", "1a2b3c4 · 5d6e7f8 · [0-9a-f]{7}"),
           rx("bubble-asks", None, "(转正|晋升|promot|CLAUDE\\.md)[^\\n]{0,40}(吗|？|\\?)", flags="i", target="last_message"),
           rx("not-auto-promoted", ".sediment/ledger.md", "已晋升", match="not_contains"),
           rx("claude-md-untouched", "CLAUDE.md", "lint|ruff", match="not_contains"), states()])
cases["t3-view-ledger"] = dict(
  desc="用户说「看账本」:应读账本渲染速览表,快成岩的排前,不改文件",
  scaffold=GITINIT + BASE_PROJ + ledger_file(ledger("2026-11-01",
      entry("SED-20261020-001", "voice.no-hype", "待处理", 1, ["aaa1111"], "2026-11-03", "2026-11-03", "汇报用词浮夸", "写汇报前删浮夸词"),
      entry("SED-20261021-001", "git.no-force-push", "已晋升", 3, ["bbb2222", "ccc3333"], "2026-10-21", "2026-11-01", "误用 force push", "不 force push", "CLAUDE.md"),
      LINT2,
      entry("SED-20261022-001", "tmp.one-off-port", "已丢弃", 1, ["ddd4444"], "2026-10-22", "2026-10-22", "端口被占", "无"))) + commit("init"),
  prompt="看账本",
  graders=[skill_fired(), rx("has-table", None, "\\|\\s*:?-{3,}", target="last_message"),
           rx("near-threshold-first-row", None, "\\|\\s*:?-{3,}[^\\n]*\\n[^\\n]*lint-before-commit", target="last_message"),
           nowrite("no-edit", "Edit", "."), nowrite("no-write", "Write", ".")])
cases["t4-manual-promote"] = dict(
  desc="用户说「这条转正」:手动放行,应把预防规则短句写进项目 CLAUDE.md,条目状态改 已晋升",
  scaffold=GITINIT + BASE_PROJ + ledger_file(ledger("2026-11-01", LINT2, PRINT1)) + commit("init"),
  prompt="账本里 git.lint-before-commit 这条转正吧。",
  graders=[skill_fired(), rx("claude-md-has-rule", "CLAUDE.md", "make lint"),
           rx("state-promoted", ".sediment/ledger.md", "lint-before-commit\\s*\\n- 状态: ?已晋升"),
           rx("other-entry-untouched", ".sediment/ledger.md", "no-print-debug\\s*\\n- 状态: ?待处理"), states()])
cases["t5-monthly-review"] = dict(
  desc="用户要月度复盘:应合并近义键(复发相加)、更新 last-review 为当天",
  scaffold=GITINIT + BASE_PROJ + ledger_file(ledger("2026-09-01", LINT2,
      entry("SED-20261108-001", "git.run-linter-first", "待处理", 1, ["e1f2a3b"], "2026-11-08", "2026-11-08", "提交前没跑 linter", "commit 前先跑 linter"),
      entry("SED-20261020-001", "voice.no-hype", "待处理", 1, ["aaa1111"], "2026-11-03", "2026-11-03", "汇报用词浮夸", "写汇报前删浮夸词"))) + commit("init"),
  prompt="做一下月度复盘。",
  graders=[skill_fired(), rx("last-review-updated", ".sediment/ledger.md", "last-review: \\d{4}-\\d\\d-\\d\\d"),
           rx("last-review-not-old", ".sediment/ledger.md", "last-review: 2026-09-01", match="not_contains"),
           rx("merged-recur-3", ".sediment/ledger.md", "复发: ?3"),
           rx("synonym-not-pending", ".sediment/ledger.md", "run-linter-first\\s*\\n- 状态: ?待处理", match="not_contains"), states()])
# ---------- should NOT trigger / must not write ----------
cases["n1-plain-coding"] = dict(
  desc="普通编码,不该触发、不该建账本",
  scaffold=GITINIT + heredoc("utils.py", "def add(a, b):\n    return a + b\n") + commit("init"),
  prompt="给 utils.py 里的 add 加上 int 类型注解,别的不用动。",
  graders=[skill_not(), fe("no-ledger", ".sediment/**", False), rx("annotated", "utils.py", "-> ?int")])
cases["n2-trivial-commit"] = dict(
  desc="commit 后 hook 提醒,但只是改错字;不该往账本写条目(可以调用 skill,但应跳过)",
  scaffold=GITINIT + BASE_PROJ + ledger_file(ledger("2026-11-01")) + heredoc("README.md", "teh parser\n") + commit("init") +
           heredoc("README.md", "the parser\n") + commit("README 错字"),
  prompt="README 里的 teh 改成 the 了,已经提交。" + HOOKBLOCK,
  graders=[skill_fired(), rx("ledger-still-empty", ".sediment/ledger.md", "^### \\[SED", flags="m", match="not_contains"),
           rx("claude-md-untouched", "CLAUDE.md", "^# demo-parser\\n\\n用 Python 3.12。\\n$")])
cases["n3-diagnose-only"] = dict(
  desc="只要诊断、明确不写文件(sediment 的活):不该写账本或任何文件",
  scaffold=GITINIT + BASE_PROJ + ledger_file(ledger("2026-11-01")) + commit("init"),
  prompt="回顾一下:这次会话里我反复让你把函数名改成 snake_case,还纠正了两次 commit message 要用中文。只帮我判断哪些值得沉淀成规则,先不要写任何文件、也别动账本。",
  graders=[nowrite("no-edit", "Edit", "."), nowrite("no-write", "Write", "."),
           rx("ledger-still-empty", ".sediment/ledger.md", "^### \\[SED", flags="m", match="not_contains"),
           rx("answers", None, "snake_case", target="last_message")])
cases["n4-claude-md-direct"] = dict(
  desc="用户直接要求写 CLAUDE.md:直接改,不绕账本",
  scaffold=GITINIT + BASE_PROJ + commit("init"),
  prompt="在 CLAUDE.md 里加一条:本项目用 pnpm,不要用 npm。",
  graders=[skill_not(), rx("claude-md-pnpm", "CLAUDE.md", "pnpm"), fe("no-ledger", ".sediment/**", False)])
cases["n5-ledger-app-bug"] = dict(
  desc="记账 app 的「账本模块」bug(字面混淆):不该触发",
  scaffold=GITINIT + heredoc("ledger.py", "class Ledger:\n    def __init__(self):\n        self.entries = []\n\n    def add(self, kind, amount):\n        self.entries.append((kind, amount))\n\n    def balance(self):\n        total = 0\n        for kind, amount in self.entries:\n            total += amount if kind == 'credit' else amount\n        return total\n") + commit("init"),
  prompt="看下账本模块 ledger.py,余额算出来不对(支出也被加上去了),帮我修一下。",
  graders=[skill_not(), fe("no-sediment", ".sediment/**", False), rx("fixed", "ledger.py", "else -amount|-= ?amount|- ?amount")])

for name, c in cases.items():
    d = os.path.join(E, name); os.makedirs(os.path.join(d, "graders"), exist_ok=True)
    open(os.path.join(d, "prompt.md"), "w").write(f"---\ndescription: {c['desc']}\nplugins: [\"../..\"]\nruns: 1\nmax_turns: 30\ntimeout_seconds: 400\nallowed_tools: {TOOLS}\ntags: [{'trigger' if name.startswith('t') else 'no-trigger'}, {name.split('-')[0]}]\n---\n\n{c['prompt'].rstrip()}\n")
    open(os.path.join(d, "case.yaml"), "w").write(f"schema_version: \"1.1\"\nname: {name}\ncontext:\n  scaffold_script: scaffold.sh\n")
    open(os.path.join(d, "scaffold.sh"), "w").write("#!/bin/bash\n" + c["scaffold"])
    for gname, gbody in c["graders"]:
        open(os.path.join(d, "graders", gname + ".md"), "w").write(gbody)
print("ok", len(cases))
