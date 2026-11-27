# Create an Outlook draft (saved to Drafts folder, NOT sent).
param(
  [Parameter(Mandatory)][string]$To,
  [string]$Cc,
  [string]$Bcc,
  [Parameter(Mandatory)][string]$Subject,
  [string]$Body,
  [string]$BodyFile,
  [switch]$Html,
  [string[]]$Attachments
)

$ErrorActionPreference = 'Stop'

try {
  if ($BodyFile) {
    if (-not (Test-Path $BodyFile)) { throw "BodyFile not found: $BodyFile" }
    $Body = Get-Content -Raw -Encoding UTF8 $BodyFile
  }
  if (-not $Body) { $Body = '' }

  $ol = New-Object -ComObject Outlook.Application
  $mail = $ol.CreateItem(0)  # olMailItem

  $mail.To = $To
  if ($Cc) { $mail.CC = $Cc }
  if ($Bcc) { $mail.BCC = $Bcc }
  $mail.Subject = $Subject

  if ($Html) { $mail.HTMLBody = $Body } else { $mail.Body = $Body }

  foreach ($att in $Attachments) {
    if (-not (Test-Path $att)) { throw "Attachment not found: $att" }
    [void]$mail.Attachments.Add((Resolve-Path $att).Path)
  }

  # Resolve recipients so Outlook flags invalid addresses now, not at send time
  [void]$mail.Recipients.ResolveAll()

  $mail.Save()  # saves into Drafts folder

  Write-Output "DRAFT_SAVED"
  Write-Output "To: $To"
  if ($Cc) { Write-Output "Cc: $Cc" }
  if ($Bcc) { Write-Output "Bcc: $Bcc" }
  Write-Output "Subject: $Subject"
} catch {
  Write-Output ("ERROR: " + $_.Exception.Message)
  exit 1
}
