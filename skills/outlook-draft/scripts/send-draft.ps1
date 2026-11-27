# Send a draft from the Drafts folder, matched by exact subject (most recent match wins).
param(
  [Parameter(Mandatory)][string]$Subject
)

$ErrorActionPreference = 'Stop'

try {
  $ol = New-Object -ComObject Outlook.Application
  $ns = $ol.GetNamespace('MAPI')
  $drafts = $ns.GetDefaultFolder(16)  # olFolderDrafts

  $target = $null
  # Items are sorted by creation time descending in most cases; iterate to find newest exact match
  foreach ($item in $drafts.Items) {
    if ($item.Subject -eq $Subject) {
      if (-not $target -or $item.CreationTime -gt $target.CreationTime) { $target = $item }
    }
  }

  if (-not $target) {
    Write-Output "NOT_FOUND: no draft with subject '$Subject'"
    exit 1
  }

  $to = $target.To
  $target.Send()
  Write-Output "DRAFT_SENT"
  Write-Output "To: $to"
  Write-Output "Subject: $Subject"
} catch {
  Write-Output ("ERROR: " + $_.Exception.Message)
  exit 1
}
