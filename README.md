# myskills

Personal Claude Code plugin marketplace — a collection of custom skills for daily workflows.

## Skills

| Skill | Description |
|-------|-------------|
| [dispatch](skills/dispatch/) | 调度台 — 一个会话当指挥，cmux 开窗口派票（按难度自动选 cglm/ckimi/opus/fable）、收工核验、Opus 审核、看板交接；换电脑配置见 skills/dispatch/references/setup-new-machine.md |
| [email-voice](skills/email-voice/) | 工作邮件语气与结构润色 — 区分 1 对 1 与群发场景、收件人分档、缓冲词限量、信息边界与减负口径 |
| [humanizer-zh](skills/humanizer-zh/) | 中文去 AI 味润色 — 去除空话、重复与模板化表达，保留事实、确定程度与作者声音（源自 op7418/Humanizer-zh） |
| [in-your-own-words](skills/in-your-own-words/) | 用自己的话复述对用户目标和待解决问题的理解，用于动手前核对意图对齐（纯手动触发 `/in-your-own-words`，源自 cursor/plugins） |
| [milwaukee-ppt](skills/milwaukee-ppt/) | Milwaukee Tool 工作汇报 PPT 格式与视觉规范 + 实战版式目录 |
| [monogatari-ppt](skills/monogatari-ppt/) | 《物语系列》风格演出规范 — 逐帧逆向的硬切/字卡/色彩语义规则 + HTML 时间轴模板(文本规则见 monogatari-prose) |
| [monogatari-prose](skills/monogatari-prose/) | 《物语系列》风格「物语腔」文字程式 — 卡面/台词/独白/三声部句式,只管文字怎么写 |
| [ppt-design-principles](skills/ppt-design-principles/) | 《写给大家看的设计书》CRAP 四原则浓缩版 — PPT 单页视觉判断框架 |
| [prompt-advise](skills/prompt-advise/) | 把模糊需求扩展成几个实质不同的候选 prompt，选定后执行或复制 |
| [reframe](skills/reframe/) | 补齐领域专业术语并借用相邻领域解法重写需求描述（纯手动触发 `/reframe`，源自 cursor/plugins） |
| [report-voice](skills/report-voice/) | 工作汇报/公告的务实用词规范 — 剔除浮夸空洞表达（邮件归 email-voice） |
| [sediment](skills/sediment/) | 复盘会话，沉淀经验为 skill / CLAUDE.md 规则 / 记忆 |
| [sharpen](skills/sharpen/) | 把任务往深处挖而非往大处扩，对标顶尖做法重写提示词（纯手动触发 `/sharpen`，源自 cursor/plugins） |

每个 skill 的完整说明见对应目录下的 `SKILL.md`。

## 开发：启用提交前测试

克隆后执行一次：`git config core.hooksPath .githooks`。改动涉及 milwaukee-ppt / ppt-review / ppt-grill / tools 时，提交前自动跑测试。

## Installation

### Via Claude Code plugin system

```bash
/plugin marketplace add WangYiTao0/myskills
```

### Via npx

```bash
npx skills add WangYiTao0/myskills
```

### Manual (local clone)

```jsonc
// ~/.claude/settings.json
{
  "plugins": [
    "/path/to/myskills"
  ]
}
```

## Repo conventions

- 每个 skill 一个目录：`skills/<name>/SKILL.md`（必须），按需加 `references/`、`assets/`、`scripts/`
- `SKILL.md` frontmatter 的 `description` 写"什么时候用 + 触发关键词"，不是"这是什么"
- 版本号只维护在 `.claude-plugin/marketplace.json` 一处
- 新增/修改 skill 后运行校验：

```bash
python3 scripts/validate.py
```

校验内容：marketplace.json 与 `skills/` 目录一一对应、SKILL.md 存在且 frontmatter 完整、无游离文件。

## On-Demand Catalog（按需外部 Skills 冷库）

看中的外部好 skills 统一冷备在 [`catalog/`](catalog/README.md)（索引清单 + 完整文件），与 `skills/` 物理隔离、不注册进 `marketplace.json`、不自动加载进日常上下文。需要专项能力时按需读取对应 `catalog/<name>/SKILL.md` 即可。
