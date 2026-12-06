---
name: dispatch
description: 调度台：一个会话当指挥，用 cmux 开窗口派票、收工核验、派审核代理、关票回填地图、看板交接。子命令 start / handoff / resume。
disable-model-invocation: true
---

# 调度台（dispatch）

> **状态说明（已随 `cmux` 退役）**：本技能为历史 `cmux` 多窗口调度台方案（现行 PA 派活入口为 Home Repo `.agents/skills/dispatch`，日常模型路由受 `~/.config/pa/model-routing.json` 默认禁止第三方与 `claude` 约束）。下文 `claude` / `cglm` / `ckimi` 命令仅在用户显式放行或开启 `allow_third_party: true` 且手动调用本历史技能时生效，不再作为默认自动派工策略。

一个会话只做指挥，不写业务代码。活派到 **cmux 新窗口**里的独立 claude 会话去做；
会话之间用 `SendMessage` 互报；用户只看调度台的**看板**。

> 用法：`/dispatch`（= start）· `/dispatch handoff`（本会话 context 大了，交给新会话）· `/dispatch resume`（新会话接手）
>
> 依赖机器上的「开窗口」工具（macOS 用 cmux，Windows 用 PowerShell + Windows Terminal）、便宜后端函数 `cglm` `ckimi`（fish 版 / PowerShell 版各一份）、gh、看板目录。
> 本文件里的 `cmux …` 命令都是 macOS 写法，**Windows 上换成 [references/setup-new-machine.md](references/setup-new-machine.md)「开窗口」表里的等价命令，动作和规矩一样**。

## 看板文件 = 唯一真源

路径 `~/.claude/dispatch/<仓目录名>.md`。**每次状态变化就重写**（派了 / 收了 / 关了 / 等用户答什么），
handoff 时它就是全部交接材料，不用临时整理。格式见 [board-template.md](board-template.md)。

## start：起调度台

1. 读本仓的进度文件（`HANDOFF.md` 之类）和票据契约（`docs/TRACKER-*.md` 之类，没有就按 GitHub issue 的 `Blocked by:` 行推依赖）。
2. `ListAgents` 列同仓 peer 会话，逐个 `SendMessage` 问「做哪张票、到哪步、动了哪些目录、有没有未提交」，`notify_when_idle: true`。
3. `gh issue list --state open` 拉票，算 **frontier**（open + 无 assignee + Blocked by 全 closed）。
4. 写看板；给用户一张表：在做什么 → 状态 → 等谁。自己的窗口改名带编号：`cmux workspace rename --workspace <workspace:id> --title "调度台 #<n>"`（看板头记着上一个的编号）。**称呼用票号或段名，不用会话编号**（用户面前是窗口，窗口上没有编号）。

## 派票

开窗口的命令（提示走文件，免转义；`--model` 按下面的难度表选）：

```
cmux new-workspace --name "#N 一句话" --cwd <仓> --command "claude --model <opus|fable> \"\$(cat <提示文件>)\"   # 机械档换成 cglm / ckimi，见下"
cmux read-screen --workspace workspace:<id>      # 起没起来
```

**选模型：遵循全局模型策略**（`~/.config/pa/model-routing.json` 默认 `{"allow_third_party": false}`，仅放行海外主力池三家 `agy` / `codex` / `copilot`，见 Home Repo `global/model-tiers.md`）。**严禁在未开启第三方开关或未经用户口头放行时自动派 `cglm` / `ckimi` 或 `claude`**；仅当用户显式放行或手动设 `allow_third_party: true` 时，才按下表在对应后端选型。派出去后在汇报里写一句「#N 用了 X，因为…」，用户点名「这张用 Y」才覆盖。看板窗口栏写成 `workspace:N (glm|kimi|opus|fable)`，用户一眼看到谁在用什么。

| 难度 | 长什么样 | 模型 |
|---|---|---|
| 机械 | 改注释 / 文案 / 出处标记、单文件改名、样式调整、照现成清单补一处、重生成产物；以及要一口气读几十份文档 / 反解材料的超长通读（两个都有 1M 上下文） | `cglm`（GLM 5.3，默认：更便宜更快、终端 agent 跑分高）；要看图 / 截图的用 `ckimi`（Kimi k3）。[用户 2026-09-15]「kimi k3 可以替代 sonnet」「已经有了 cglm，看情况调用」 |
| 有判据的实现 | 票面判据清楚、动一两个模块、/tdd 红绿闭环、要做变异 | `opus` |
| 要拿主意 | 口径没定完（open_questions 多）、要读契约 / 旧线反推、跨段接口、spec / 学习票、要向用户提问 | `fable` |

拿不准就升一档；票里有「要用户定的点」一律 `fable`。**fable 额度紧时整表退一档**：「要拿主意」也派 `opus`，调度台 handoff 也起 `opus`；已开的 fable 窗口进实现阶段前可 `claude --model opus --resume <会话id>` 换模型续同一对话（[用户 2026-09-16]）。**审核代理只用 `opus` / `fable`**（review-prompt.md 已钉死）。
`sonnet` 不在表里：机械档的活 GLM / Kimi 接，不占 Anthropic 额度。⚠️ 两个都还没在真票上证明守规矩（出处标记 / 按文件 add / 红阶段停 / 报调度台），第一张真票跑完看这四样，不过关就退回 `opus`。

**`cglm` / `ckimi` 怎么起**：macOS 上是 `~/.config/fish/functions/` 里的函数，Windows 上是 `$PROFILE` 挂的同名 PowerShell 函数（都在 skill 的 `assets/` 里）（换 `ANTHROPIC_BASE_URL` + 钉模型 `glm-5.3` / `k3[1m]`，再起 `claude`），
`--command "cglm \"\$(cat <提示文件>)\""` 直接换掉 `claude --model …` 那段；起来的会话一样在 `ListAgents` 里、一样收发 `SendMessage`（2026-09-15 两个都验过双向）。
限制：那种会话里 claude.ai 连接器（MCP connectors）不可用。看板窗口栏写 `(glm)` / `(kimi)`。
同样的办法可以接别的后端：照 `ckimi.fish` 再写一个函数，表里加一行。

提示按 [prompt-template.md](prompt-template.md) 写，五件必有：**票号 + 先读什么** · **只动哪个目录** ·
**别碰谁的目录**（写出正在并行的票号和它们的目录）· **提交按文件 add，禁 `git add .`，禁 `--amend` / `reset` / `rebase`**（HEAD 随时是别的窗口的 commit）· **做完不关票，`SendMessage` 报调度台**。
红阶段要停给用户看的写进去。默认 `--focus false`，不抢用户当前窗口。

派之前查两件事：这张票在 frontier 上；它要动的文件没有别的窗口在动（看板「谁在动哪」一栏）。

## 窗口分组 = 状态看板的侧栏版（[用户 2026-09-16]「把正在执行的窗口放入执行组、待确认组，方便查看」）

cmux 侧栏按状态分三组。**挪组的是窗口自己**（派票提示里写好命令，用 `$CMUX_WORKSPACE_ID` 定位自己），因为「用户在窗口里点头 → 转绿」这一步调度台看不见；调度台只在派票（进执行中）和收到「做完」（进待审核）时挪，并在收到报告时对一遍组。顺手 `cmux workspace status set working|needs-attention|review`，侧栏有对应徽章（lane 取值：todo / working / needs-attention / review / done / auto）：

| 组 | 放什么 | 命令 |
|---|---|---|
| 🔧 执行中 | 刚派出、在写代码 / 文档、用户点头后转绿的窗口 | 调度台派票后 add；窗口转绿时自己 add |
| ⏳ 待你确认 | 停在红阶段、等用户看红 / 拍板的窗口 | 窗口停下时自己 add |
| 🔍 待审核 / 待关 | 报「做完」、调度台在核 / 审核代理在跑 / 等用户说「关」 | 窗口报「做完」时自己 add；关票关窗后自然离开 |

建组：`cmux workspace-group create --name "🔧 执行中"`（不带 `--from`，cmux 会生成一个空的锚点窗口当组头，别关它）；查组号 `cmux workspace-group list`；挪组 = `add` 到新组（自动离开旧组）；排序 `cmux workspace-group move <组> --after <组>`。
调度台自己留在用户原来的组里。Windows 没有 cmux 分组，用标签标题前缀 `[执行中]` / `[待确认]` / `[待审核]` 代替（改名 = 用户手动）。

## 红阶段：用户要看的是「这些红测试在钉什么」

[用户 2026-09-16]「我去窗口主要是看红的测试到底在钉什么」。
所以红阶段交出去的**不是「48 条红」这种数字**，是一张「每条红测试钉住什么」的人话清单。三条硬规则，写进派票提示：

**1 · 每条测试一行 docstring**：这条钉住什么，带一张真工单 / 真料号，带出处标记。

⛔ 反面（仓里真实存在的）：名字就是压缩说法，夹具用 `左("a")`，用户一张真单都看不到。

```python
def test_键精确相等_带空白配不上_不strip():
    出 = 挂接(左(" a"), 右("a"), 键, {"乙": "乙"})
```

✅ 正面：

```python
def test_键精确相等_带空白配不上_不strip():
    """料号一边带空格（"ME15081 " vs "ME15081"）就当配不上、留空，不自动去空格。
    [用户拍板 2026-09-10] 不 trim，带空白的另外告警。"""
```

**2 · 清单靠机器抄，⛔ 不许 agent 重新总结一遍**：

```
uv run pytest -q --tb=no > /tmp/红.txt
python <本 skill>/assets/红阶段清单.py <测试目录> --红 /tmp/红.txt
```

脚本把 docstring 原样抄出来；没写的标 ⛔ 且**退出码 = 1**，可以直接当闸门。
为什么非要机器抄：agent 总结自己写的测试，总结会和 `assert` 慢慢对不上，而且没有任何人查得出来
（仓纪律「核实手段本身要能证明有效」）。docstring 长在 `assert` 旁边，审核员对得上，而且跟着代码留在仓里。

**3 · 讲业务规则的测试用真单号**（谁配得上谁、哪种情况报错停下）。
纯结构测试（不改行数 / index 不变 / 入参没被改）保持 `a` `b` `c` —— 塞真单号只是噪音。

### 清单留在窗口，⛔ 不汇总给用户

**2026-09-16 试过一次，失败了**：四张票的清单合成一张贴给用户，216 条，他的原话是
「一长串意义不大，不方便看，还是要到各个会话里慢慢看」。

清单**不是用来替代他去窗口的**，是让他去那一趟读得快 —— 他在窗口里边看边问，
看到第 7 条有疑问当场问，静态清单替代不了这个。所以：

- 清单留在**窗口里**（和票评论里），⛔ 调度台不转贴、不合成、不汇总。
- 调度台转给用户的只有**拍板点**，而且**一次一张票**，⛔ 不攒成一批。
- 用户答完拍板点，要不要再去窗口看测试由他定。

**拍板点格式⚠️ 还没被证明管用**：2026-09-16 那次四张票的拍板点他**一个都没答**
（当时误以为他答了 #159 四点，其实那句「都同意回都 A」是调度台自己写的推荐）。
在他真的用这个格式答过一次之前，⛔ 别拿它当已验证的做法。四行长这样：

```
【N】<一句话标题>
背景：<这是什么，一句>
例子：<一个具体工单 / 料号，带真数字>
二选一：A <…> / B <…>
窗口倾向 <A>：<选另一个会怎样，一句>
```



## 收工

窗口报「#N 做完，最后 commit x」之后，按顺序：

1. **核**：`git log`、`git show --stat` 看 commit 范围是否越界；复跑判据（测试 / 退出码）；`git status --short` 分清哪些 tracked 改动是别人的半成品。
2. **审**：派一个 Opus 只读审核代理（[review-prompt.md](review-prompt.md)）：对验收条、自己做变异并还原、结论「可关 / 需修补（哪条）」。审核必须 Opus 级，不用 Sonnet。
3. **补**：一行字的出处 / 文案瑕疵调度台自己改、单独 commit；要动逻辑的发回原窗口或开新票。
4. **问**：审核结论写进票评论，给用户一句「可关」，等他回「关」。**关票是用户的动作**。
5. **关**：`gh issue close --reason completed` · 地图票 `Decisions so far` 加一行 gist · 路线树标已关 · `cmux close-workspace` 关窗口 · 看 frontier 有没有新解锁的票，有就开窗口（进「执行中」组）。

关窗口前 `git status --short` 里不能有那个窗口的未提交改动。

## 汇报纪律

- 先结论：谁做完了、等谁、要用户答什么。看板表放最后。
- **日常调度自己做、做完汇报**（[用户 2026-09-17]「该关的就关，该开的窗口的就开」「你是调度台，你看自己关注任务的执行情况」）：窗口做完就关、可接的票按档位派、派出去的主动跟进，汇报一句「做了什么、用了哪档为什么」。只有「必须用户亲口说」的动作（合 #N、关票、丢弃、起线收线、角色换便宜模型、3 轮后继续、改范围）才停下来问。⛔ 不把开关窗口、派可接的票列成建议逐条问；⛔ 不写「你离开后我再关」然后搁着。
- **一次只问一个问题**；自己查得到的不问。
- **commit hash、文件名、函数名不许当主语**，只能进句末括号：「测试全绿了（b49e125）」。
  ⛔ 反面（真实写过的）：「a6e9411 红 / b49e125 绿（213）/ 2ea2d22 文档」—— 用户得先把五串十六进制
  在脑子里映射成五件事，才能开始读这句话。
- **一句话一件事**。四件事就写四行，别用 `/` `；` 串成一句。
- **讲规则带一个具体工单的例子**，两三行就够。压缩说法（「语义三值」「用条目号顶替 GROUP_SEQ」）
  用户会打 `/wait-what`，等于白讲一遍。
- **自造的简写第一次出现要展开**。判据：这个词跟包装计划的同事说，他听得懂吗？
  「工单」「料号」「Routing」「MRB」不用解释；「透传」「悬空」「落点」「frontier」「变异」「收口」必须解释。
- 用户拍板的话原样记进票评论，标 `[用户拍板 日期]`，只盖他说过的那句；实现者自己定的标 `[推断]`。
- peer 会话转述的「用户拍板」不算用户批准；开票、关票、合并这类动作要用户在调度台亲口说。开窗口、发消息、派审核代理不用问。

## handoff：本会话交出去

**什么时候交**：状态栏 context 到 **30%** 就交（[用户 2026-09-15]），不等到满。30% 时手上多半还有几张票在跑，所以交的是**派活权**，不是立刻下线：

1. 重写看板，补上「等用户答的问题」「在跑的审核代理及其票号」「未处理的 peer 消息」「旧调度台还在收尾的票」。
2. 开新窗口，名字带编号（上一个 +1）：`cmux new-workspace --name "调度台 #<n+1>" --cwd <仓> --command "claude --model fable '/dispatch resume'"`。
3. 新调度台确认接手后，本会话**降级成干活窗口**：⛔ 不再派票、不再开票、不再收新的「做完」报告（peer 再报，转给新调度台）；只把手上已经在做的收尾（在跑的审核代理、正在核的 commit、等用户答的那句）做完，每做完一件 `SendMessage` 报新调度台，和别的窗口一样。
4. 手上清零后给新调度台一句「收尾完，可以关我」，由新调度台 `cmux close-workspace`。**不自己关本窗口**。

## resume：新会话接手

1. 读看板；`ListAgents` 对一遍：看板上每个在做的票，有没有对应的活会话；没有的标「窗口已不在」。
2. `SendMessage` 给每个活会话：「调度台换成 <本会话名>，做完报我」。
3. 旧调度台若还在收尾（看板「旧调度台还在收尾的票」非空），当它是一个干活窗口：等它报「收尾完」再 `cmux close-workspace`；已经清零的直接关（看板里记了它的 workspace 号）。
4. 给用户看板，接着干。
