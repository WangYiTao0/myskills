---
name: outlook-draft
description: Create and send emails via the locally installed Outlook desktop app (Windows COM automation). Use whenever the user asks to "send an email", "draft an email", "发邮件", "存草稿", "create an Outlook draft", or wants to email someone from their Outlook account. Drafts are saved to the Drafts folder first for user review; only send after explicit confirmation.
---

# Outlook Draft & Send

Send email through the user's locally installed Outlook desktop app via PowerShell COM automation. Works because Outlook is installed and configured with the user's account — the email genuinely goes out from their mailbox.

## 使用条件（不满足就不要启动本 skill）

- **仅 Windows**：依赖本机 Outlook 桌面客户端的 COM 接口（`Outlook.Application`），macOS / Linux / 网页版 Outlook 不可用。
- **Outlook 桌面版已安装并登录好账号**：首次使用若 COM 调用失败，让用户先手动打开一次 Outlook 再重试。
- **Outlook 空闲**：Outlook 弹着对话框/正在同步时 COM 会返回 `RPC_E_CALL_REJECTED (80010001)`——脚本内已带重试，仍失败就提示用户关掉 Outlook 里的弹窗。
- **公司 IT 策略未禁止程序化访问**：部分公司会弹"是否允许程序访问邮箱"的警告框或直接禁用；遇到就停，如实报告，不要尝试绕过。
- **不能读 Teams**：Teams 客户端没有等价 COM 接口，本 skill 只管邮件；读收件箱/发件箱走同一 COM 通道（`GetDefaultFolder(6)` 收件箱、`(5)` 发件箱），但批量读取正文前先征得用户同意。
- 发送是外发动作：草稿落 Drafts 箱后展示完整内容，**必须拿到当次明确的"发/send"确认才发送**，之前说过"帮我发"不算数。

## Workflow (mandatory)

1. **Compose** — collect To/Cc/Bcc, Subject, Body from the user. If the user gives only a rough idea, draft the body and show it to them first. Follow `style.md` (David.Wang's email style rules, distilled from his Sent Items) for greeting, structure, closing, and signature.
2. **Save as draft** — run `scripts/new-draft.ps1`. The mail lands in Outlook's 草稿箱 (Drafts). Never send in this step.
3. **User review** — tell the user the draft is in their Drafts folder and show them the full content (recipients, subject, body).
4. **Send only on explicit confirmation** — run `scripts/send-draft.ps1` with the exact subject to locate and send the draft. Do not send just because the user asked for a draft earlier; each send needs its own "发/send" confirmation.

## Usage

Create a draft (run via Git Bash):

```bash
powershell -NoProfile -ExecutionPolicy Bypass -File "$HOME/.claude/skills/outlook-draft/scripts/new-draft.ps1" \
  -To "a@x.com;b@x.com" -Cc "c@x.com" -Subject "主题" -Body "正文"
```

- Multiple recipients: separate with `;` inside one argument.
- Long or multi-line body: write it to a temp file and pass `-BodyFile path` instead of `-Body`. Use `-Html` if the body is HTML.
- Attachments: `-Attachments "C:\path\a.pdf","C:\path\b.xlsx"`.

Send a draft previously created (matches by exact subject, most recent first):

```bash
powershell -NoProfile -ExecutionPolicy Bypass -File "$HOME/.claude/skills/outlook-draft/scripts/send-draft.ps1" -Subject "主题"
```

## Notes

- Requires Outlook desktop installed with a configured account; if COM fails, report the error and ask the user to open Outlook once and retry.
- The scripts output the result as plain text (`DRAFT_SAVED` / `DRAFT_SENT` / `NOT_FOUND` / `ERROR: ...`) — check it before telling the user it worked.
- Sending email is an outward-facing action: always show the final content and get explicit confirmation before sending, even if the user earlier described the email.
