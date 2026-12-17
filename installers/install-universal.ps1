<#
.SYNOPSIS
  Install, update, verify or uninstall the yt-longform Agent Skill for the AI agents present on this machine.
.DESCRIPTION
  One canonical package (the folder above this script, with SHA256_MANIFEST.txt) is installed into each
  selected agent's official skill folder. Destinations shared by several agents get one copy only.
  Existing copies are hashed and backed up before replacement; locally modified or newer copies are never
  overwritten without -Force. An existing link that points at the canonical package is kept as is.
  Windows PowerShell 5.1+ and PowerShell 7 (Windows, macOS, Linux).
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File installers\install-universal.ps1                       # detected agents
  powershell -ExecutionPolicy Bypass -File installers\install-universal.ps1 -Agents codex,cursor  # chosen agents
  powershell -ExecutionPolicy Bypass -File installers\install-universal.ps1 -Mode verify
#>
param(
  [ValidateSet('install', 'update', 'verify', 'uninstall', 'list')] [string]$Mode = 'install',
  [string[]]$Agents = @(),          # empty = every detected agent
  [string]$Source = '',             # canonical package; default = parent of this script's folder
  [switch]$Native,                  # Gemini CLI: ~/.gemini/skills; OpenCode: always its own ~/.config/opencode/skills
  [switch]$Link,                    # create a directory link (junction/symlink) to the canonical package instead of a copy
  [switch]$Force,                   # replace locally modified or newer copies (they are still backed up)
  [string]$HomeDir = $HOME          # home folder whose agent skill folders are used (for testing)
)
$ErrorActionPreference = 'Stop'
$SkillId = 'yt-longform'
if (-not $Source) { $Source = Split-Path -Parent $PSScriptRoot }
$Source = (Resolve-Path $Source).Path
$H = $HomeDir
function P([string[]]$parts) { $p = $H; foreach ($x in $parts) { $p = Join-Path $p $x }; $p }
function Has([string]$cmd) { [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }
$IsWin = ($env:OS -eq 'Windows_NT')
$UseLink = [bool]$Link

# ---- agent table: verified official personal skill folders (see adapters/*/README.md) ----
$AgentTable = [ordered]@{
  'claude-code'    = @{ Name = 'Claude Code';    Dest = (P '.claude','skills');           Scans = @((P '.claude','skills'))
                        Detect = { (Has 'claude') -or (Test-Path (P '.claude')) } }
  'codex'          = @{ Name = 'OpenAI Codex';   Dest = (P '.agents','skills');           Scans = @((P '.agents','skills'))
                        Detect = { (Has 'codex') -or (Test-Path (P '.codex')) } }
  'gemini-cli'     = @{ Name = 'Gemini CLI';     Dest = $(if ($Native) { P '.gemini','skills' } else { P '.agents','skills' })
                        Scans = @((P '.agents','skills'), (P '.gemini','skills'))
                        Detect = { Has 'gemini' } }   # ~/.gemini alone is not proof: Google Antigravity also uses it
  'github-copilot' = @{ Name = 'GitHub Copilot'; Dest = (P '.copilot','skills');          Scans = @((P '.copilot','skills'))
                        Detect = { (Has 'code') -or (Has 'code-insiders') -or (Test-Path (P '.copilot')) } }
  'opencode'       = @{ Name = 'OpenCode';       Dest = (P '.config','opencode','skills'); Scans = @((P '.config','opencode','skills'), (P '.claude','skills'), (P '.agents','skills'))
                        Detect = { (Has 'opencode') -or (Test-Path (P '.config','opencode')) } }
  'cursor'         = @{ Name = 'Cursor';         Dest = (P '.claude','skills');           Scans = @((P '.claude','skills'))
                        Detect = { (Has 'cursor') -or (Test-Path (P '.cursor')) -or ($env:LOCALAPPDATA -and (Test-Path (Join-Path $env:LOCALAPPDATA 'Programs\cursor'))) } }
}

function Read-Manifest([string]$dir) {
  $m = Join-Path $dir 'SHA256_MANIFEST.txt'
  if (-not (Test-Path $m)) { return $null }
  $map = [ordered]@{}
  foreach ($line in [IO.File]::ReadAllLines($m)) { if ($line -match '^([0-9a-f]{64})  (.+)$') { $map[$Matches[2]] = $Matches[1] } }
  $map
}
function Hash([string]$f) { (Get-FileHash -Algorithm SHA256 -LiteralPath $f).Hash.ToLower() }
function Test-Tree([string]$dir, $manifest) {   # returns list of problems (empty = identical)
  $bad = New-Object System.Collections.Generic.List[string]
  foreach ($rel in $manifest.Keys) {
    $f = Join-Path $dir $rel
    if (-not (Test-Path -LiteralPath $f)) { $bad.Add("missing $rel") } elseif ((Hash $f) -ne $manifest[$rel]) { $bad.Add("changed $rel") }
  }
  $bad
}
function Get-LinkTarget([string]$p) {
  $i = Get-Item -LiteralPath $p -Force
  if ($i.Attributes -band [IO.FileAttributes]::ReparsePoint) { $t = @($i.Target)[0]; if ($t) { return [IO.Path]::GetFullPath(($t -replace '^\\\\\?\\', '')) } ; return '?' }
  $null
}
function Same([string]$a, [string]$b) { [IO.Path]::GetFullPath($a).TrimEnd('\','/') -ieq [IO.Path]::GetFullPath($b).TrimEnd('\','/') }
function Version-Of([string]$dir) { $v = Join-Path $dir 'VERSION'; if (Test-Path $v) { try { return [version]((Get-Content $v -Raw).Trim()) } catch {} } ; [version]'0.0.0' }
$Stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$BackupRoot = Join-Path (P '.yt-longform-backups') $Stamp
function Backup([string]$dir, [string]$tag) {
  $dst = Join-Path $BackupRoot $tag
  New-Item -ItemType Directory -Force $dst | Out-Null
  Copy-Item -LiteralPath $dir -Destination $dst -Recurse -Force
  Join-Path $dst (Split-Path $dir -Leaf)
}
function Remove-Dir([string]$dir) {
  if (Get-LinkTarget $dir) { if ($IsWin) { cmd /c rmdir "`"$dir`"" | Out-Null } else { Remove-Item -LiteralPath $dir -Force } }
  else { Remove-Item -LiteralPath $dir -Recurse -Force }
}
function Copy-Package([string]$dest, $manifest) {
  foreach ($rel in @($manifest.Keys) + 'SHA256_MANIFEST.txt') {
    $to = Join-Path $dest $rel; $d = Split-Path $to -Parent
    if (-not (Test-Path $d)) { New-Item -ItemType Directory -Force $d | Out-Null }
    Copy-Item -LiteralPath (Join-Path $Source $rel) -Destination $to -Force
  }
  @{ skill = $SkillId; version = (Get-Content (Join-Path $Source 'VERSION') -Raw).Trim(); source = $Source; installed = (Get-Date).ToString('s')
     manifest_sha256 = (Hash (Join-Path $Source 'SHA256_MANIFEST.txt')) } | ConvertTo-Json | Set-Content -Encoding UTF8 (Join-Path $dest '.yt-longform-install.json')
}
function New-Link([string]$dest) {
  if ($IsWin) { New-Item -ItemType Junction -Path $dest -Target $Source | Out-Null } else { New-Item -ItemType SymbolicLink -Path $dest -Target $Source | Out-Null }
}

# ---- source check ----
$Manifest = Read-Manifest $Source
if (-not $Manifest) { throw "SHA256_MANIFEST.txt missing in $Source" }
$srcProblems = Test-Tree $Source $Manifest
if ($Mode -ne 'list' -and $srcProblems.Count) { throw "Canonical package does not match its manifest (regenerate with scripts/make_manifest.py): $($srcProblems | Select-Object -First 5)" }
$SrcVersion = Version-Of $Source

# ---- choose agents ----
$detected = @($AgentTable.Keys | Where-Object { & $AgentTable[$_].Detect })
if ($Mode -eq 'list') {
  foreach ($k in $AgentTable.Keys) { '{0,-15} detected={1,-5} dest={2}' -f $k, ($detected -contains $k), (Join-Path $AgentTable[$k].Dest $SkillId) }
  return
}
$selected = if ($Agents.Count) { @($Agents | ForEach-Object { $_ -split ',' } | ForEach-Object { $_.Trim().ToLower() } | Where-Object { $_ }) } else { $detected }
$unknown = @($selected | Where-Object { -not $AgentTable.Contains($_) })
if ($unknown.Count) { throw "Unknown agent(s): $($unknown -join ', '). Known: $($AgentTable.Keys -join ', ')" }

# one destination per folder; an agent reuses a planned folder it already scans
$plan = [ordered]@{}   # dest dir -> list of agents
foreach ($k in $AgentTable.Keys) {
  if ($selected -notcontains $k) { continue }
  $reuse = @(if (-not $Native) { $plan.Keys | Where-Object { $d = $_; @($AgentTable[$k].Scans | Where-Object { Same $_ $d }).Count } })
  if (-not $reuse.Count -and -not $Native -and $k -eq 'opencode') { $reuse = @($AgentTable[$k].Scans[1..2] | Where-Object { Test-Path (Join-Path $_ $SkillId) } | Select-Object -First 1) }
  $dest = if ($reuse.Count) { [string]$reuse[0] } else { $AgentTable[$k].Dest }
  if (-not [IO.Path]::IsPathRooted($dest)) { throw "internal error: relative destination '$dest' for $k" }
  if (-not $plan.Contains($dest)) { $plan[$dest] = New-Object System.Collections.Generic.List[string] }
  $plan[$dest].Add($k)
}

$report = New-Object System.Collections.Generic.List[object]
foreach ($dir in $plan.Keys) {
  $who = ($plan[$dir] | ForEach-Object { $AgentTable[$_].Name }) -join ', '
  $dest = Join-Path $dir $SkillId
  $exists = Test-Path -LiteralPath $dest
  $linkTarget = if ($exists) { Get-LinkTarget $dest } else { $null }
  $status = ''; $detail = ''
  switch ($Mode) {
    'verify' {
      if (-not $exists) { $status = 'NOT INSTALLED' }
      else { $p = Test-Tree $dest $Manifest
             $status = if ($p.Count) { 'MISMATCH' } else { 'OK' }
             $detail = if ($linkTarget) { "link -> $linkTarget; " } else { 'copy; ' }
             if ($p.Count) { $detail += ($p | Select-Object -First 3) -join '; ' } else { $detail += "$($Manifest.Count) files match manifest" } }
    }
    'uninstall' {
      if (-not $exists) { $status = 'ABSENT' }
      else {
        $sharers = @($AgentTable.Keys | Where-Object { $detected -contains $_ -and $selected -notcontains $_ -and @($AgentTable[$_].Scans | Where-Object { Same $_ $dir }).Count })
        if ($sharers.Count -and -not $Force) { $status = 'KEPT'; $detail = "also used by $($sharers -join ', '); pass -Force to remove" }
        else { if (-not $linkTarget) { $b = Backup $dest ($dir -replace '[:\\/]', '_'); $detail = "backup $b" } else { $detail = "removed link only (canonical untouched)" }
               Remove-Dir $dest; $status = 'REMOVED' }
      }
    }
    default {   # install / update
      if ($exists -and $linkTarget -and (Same $linkTarget $Source)) {
        $p = Test-Tree $dest $Manifest; $status = if ($p.Count) { 'ERROR' } else { 'LINKED' }; $detail = "link -> canonical package"
      }
      elseif ($exists -and $linkTarget) { if ($Force) { Remove-Dir $dest; $exists = $false } else { $status = 'CONFLICT'; $detail = "link to another folder: $linkTarget (use -Force)" } }
      if (-not $status -and $exists) {
        $p = Test-Tree $dest $Manifest
        if (-not $p.Count) { $status = 'UP TO DATE'; $detail = "$($Manifest.Count) files match" }
        else {
          $own = Read-Manifest $dest; $ownOk = $own -and -not (Test-Tree $dest $own).Count
          $destVer = Version-Of $dest
          if ($destVer -gt $SrcVersion -and -not $Force) { $status = 'SKIPPED'; $detail = "installed $destVer is newer than $SrcVersion (use -Force)" }
          elseif (-not $ownOk -and -not $Force) { $status = 'SKIPPED'; $detail = "locally modified copy (differs from its own manifest) - not overwritten; use -Force" }
          else { $b = Backup $dest ($dir -replace '[:\\/]', '_'); Remove-Dir $dest; $exists = $false; $detail = "previous $destVer backed up to $b; " }
        }
      }
      if (-not $status) {
        if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Force $dir | Out-Null }
        if ($UseLink) { New-Link $dest; $detail += 'linked' } else { Copy-Package $dest $Manifest; $detail += 'copied' }
        $p = Test-Tree $dest $Manifest
        $status = if ($p.Count) { 'ERROR' } else { 'INSTALLED' }
        $detail += "; verified $($Manifest.Count) files"
      }
    }
  }
  $report.Add([pscustomobject]@{ Agents = $who; Destination = $dest; Status = $status; Detail = $detail })
}
foreach ($k in $AgentTable.Keys) {
  if ($selected -notcontains $k) { $report.Add([pscustomobject]@{ Agents = $AgentTable[$k].Name; Destination = '-'; Status = 'SKIPPED (not detected / not selected)'; Detail = '' }) }
}
"yt-longform $SrcVersion  mode=$Mode  source=$Source"
$report | Format-Table -AutoSize -Wrap | Out-String -Width 220
$log = P '.yt-longform-backups'
New-Item -ItemType Directory -Force $log | Out-Null
$report | ConvertTo-Json | Set-Content -Encoding UTF8 (Join-Path $log "install-log-$Stamp-$Mode.json")
if (@($report | Where-Object { $_.Status -in 'ERROR', 'MISMATCH', 'CONFLICT' }).Count) { exit 1 }
