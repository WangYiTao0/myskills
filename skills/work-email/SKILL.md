---
name: work-email
description: 工作邮件全流程编排：识别项目归属、分流原线程回复/新建发送/无需处理、自动解析收件人唯一直接上司抄送（绝不越级）、叠加 email-voice 与个人发件风格基线起草或精修，并在公司电脑安全写入 Outlook 草稿箱（绝不自动发送）。当需要写工作邮件、回复项目邮件、批量判断待回邮件、核对抄送人或把草稿存入 Outlook 时使用。
---

# 工作邮件专职编排流程

将项目上下文、组织架构抄送规则与个人发件风格串联成一条确定、安全的工作邮件起草与精修流水线。

## 硬红线

1. **绝不自动发送**：只产出待发邮件卡片，或在公司电脑经用户确认后存入 Outlook 草稿箱（`.Save()`）；任何发送动作必须由用户亲自在 Outlook 中完成。
2. **绝不越级抄送**：只建议收件人的**唯一直接上司**；收件人本身已是发件人上级时，严禁自动抄送其上级；不展开隔级上司。
3. **公司数据严格隔离**：员工姓名、邮箱、组织架构与邮件原文仅存于私有 `work-memory` 仓或公司电脑本地，严禁写入公开仓（Home Repo / myskills / machine-setup）。

## 路径定位（不写死单机路径）

- `work-memory` 私有仓：Mac `~/Repo/work-memory`，公司电脑 `%USERPROFILE%\Repo\work-memory`
- `pa-memory` 记忆库：Mac `~/Repo/my_home_repo_config/pa-memory`，公司电脑 `%USERPROFILE%\Repo\my_home_repo_config\pa-memory`
- 同包语气规范：`../email-voice/SKILL.md`
- 个人发件风格基线：`references/personal-style.md`

## 五步执行流程

### 第 1 步：识别项目归属与邮件上下文
- 读取 `<pa-memory>/projects/registry.toml` 与相关项目的 `CONTEXT.md`，定位本次事项归属的项目与最新进展。
- 按收件人只读查询 `<pa-memory>/agent-memory/_email_profiles/profiles.json`（若无则查 `profiles.md`），提前确认该收件人是否已有已生效的分人发件偏好与信息边界档案（未命中或档案不存在时跳过，不报错）。
- 在 `<work-memory>` 目录执行只读检索，确认近期是否已有相关邮件线程：
  ```bash
  python3 -m work_memory.cli search-daily <work-memory>/data --query "<关键词>" --limit 10
  ```
- 匹配不到项目时明确标「无明确关联项目」，不硬凑关联。

### 第 2 步：动作分流（回复 vs 新建 vs 归档）
按上下文与待办意图判定处理方式：
- **原线程回复（`reply` / `reply_all`）**：已有未结邮件线程且对方在等回复、补充数据或确认结论。
- **新建发送（`new`）**：主动推进事项、跨部门协调、催办、启动需求收集或发送全新通知。
- **无需回复（归档）**：纯告知/纯抄送、线程内已办结或无需本人动作；直接说明原因即可，不强行起草。

### 第 3 步：解析收件人直属上司（抄送建议）
对非群发/非纯告知的工作邮件，运行 `work-memory` 抄送解析 CLI：
```bash
python3 -m work_memory.cli resolve-cc <work-memory>/data/org/contacts_cache.json \
  --to "<收件人1>" [--to "<收件人2>"] [--cc "<已有抄送>"]
```
- **仅在公司电脑且返回 `not_in_cache` / `cache_missing` 时**：可只读运行 `<work-memory>/scripts/sync-org-cache.ps1 -Query "<邮箱或姓名>"` 实时补查并更新本地缓存后再解析。
- **抄送判断**：
  - 跨部门协调、重要进度对齐、催办或需主管知悉事项 → 默认采纳 `suggested_cc`，并在卡片中逐位标注「`<收件人>` 的直属上司」。
  - 轻量 1 对 1 快速确认 → 将 `suggested_cc` 标为「可选抄送」由用户决定。
  - 遇到 `is_sender_superior`、`distribution_list`、`external_recipient`、`ambiguous_name`、`no_manager_in_directory` 或 `not_in_cache` → 按返回状态明确提示，**绝不猜测或越级抄送**。

### 第 4 步：叠加规范与个人风格起草 / 精修
1. 读取 `../email-voice/SKILL.md`，严格执行场景结构（1 对 1 五件套 vs 群发四件套）、收件人语气分档、缓冲词配额与内部信息边界隔离。
2. 读取 `references/personal-style.md`，对齐用户真实的语言习惯（中英夹杂、称呼、结构密度、落款），不写成千篇一律的模板腔。
3. **叠加收件人专属档案（按需）**：若第 1 步在 `<pa-memory>/agent-memory/_email_profiles/profiles.json`（或 `profiles.md`）中命中了本次主要收件人，优先叠加该对象的**信息边界（哪些内部细节不该说）、称呼/落款/语气习惯与抄送习惯**；未命中时回退通用 `email-voice` + `personal-style.md`。分人档案仅作风格与边界参考，不得凌驾用户当次明确指示与 `email-voice` 红线；单样本/低频档案慎用。
4. 核对硬红线：绝不编造 deadline、数字或承诺；用户未给时间节点且场景需要时留空并询问。

### 第 5 步：安全交付（待发卡片 / 公司电脑存草稿箱）
默认输出**待发邮件卡片**：
- **项目归属**：`<项目名或无明确关联>`
- **动作类型**：`原线程回复` / `新建发送` / `无需回复`
- **To**：`<收件人列表>`
- **CC**：`<建议抄送列表，逐位注明「谁的直属上司」或「已有抄送」；若有边界提示单列说明>`
- **Subject**：`<主题行>`
- **正文**：`<完整可直接发送的正文>`
- **修改与风控提示**：简述精修要点、**是否命中收件人专属偏好档案**（若命中则简述应用了哪些信息边界或语气调整，未命中则注明回退通用基线）及任何未命中缓存/需人工确认项（纯起草无原稿时可只写档案命中状态与风控提示）。

**公司电脑落草稿箱（仅用户明确同意时执行）**：
将 `{mode, to, cc, subject, body, reply_entry_id}` 写入临时 UTF-8 JSON，执行：
```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File <work-memory>\scripts\create-outlook-draft.ps1 -SpecJson <tmp.json>
```
脚本只调用 `.Save()` 存入 Drafts（绝无 `.Send()`），跑完立即删除临时 JSON 并回报草稿已就绪，请用户在 Outlook 草稿箱核对后亲自发送。
