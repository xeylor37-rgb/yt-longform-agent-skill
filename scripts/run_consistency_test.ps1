# Character consistency test with the real Lemo-Opuscar renderer (stills only, about 1 minute). Windows PowerShell 5.1+.
# Usage: powershell -ExecutionPolicy Bypass -File scripts\run_consistency_test.ps1 [-Out <dir>] [-Lemo <lemo-opuscar path>]
param([string]$Out = '', [string]$Lemo = $(if ($env:LEMO) { $env:LEMO } else { Join-Path $HOME 'lemo-opuscar' }))
$ErrorActionPreference = 'Stop'
$Skill = Split-Path -Parent $PSScriptRoot
$Test  = Join-Path $Skill 'examples\character_scene_examples\consistency_test'
if (-not $Out) { $Out = Join-Path $Test 'out' }
if (-not (Test-Path (Join-Path $Lemo 'core\render\still.mjs'))) { Write-Host "Lemo-Opuscar not found at $Lemo - install it (see references\LEMO_OPUSCAR_WORKFLOW.md) or pass -Lemo. Test NOT RUN."; exit 2 }
if (-not (Get-Command node -ErrorAction SilentlyContinue)) { Write-Host 'Node.js not on PATH. Test NOT RUN.'; exit 2 }
# Lemo-Opuscar refuses '..' paths, so assemble a self-contained film folder.
$Film = Join-Path ([IO.Path]::GetTempPath()) ("yt-longform-consistency-" + [guid]::NewGuid().ToString('N').Substring(0,8))
New-Item -ItemType Directory -Force (Join-Path $Film 'rig'), $Out | Out-Null
Copy-Item (Join-Path $Test 'index.html') $Film
Copy-Item (Join-Path $Skill 'character_system\rig\*.js') (Join-Path $Film 'rig')
Push-Location $Lemo
try {
  & node core/render/still.mjs $Film 1 5 9 14 19 --out $Out
  if ($LASTEXITCODE -ne 0) { throw "still.mjs failed ($LASTEXITCODE)" }
  $py = @('.venv\Scripts\python.exe', '.venv/bin/python') | Where-Object { Test-Path $_ } | Select-Object -First 1
  $imgs = @(Get-ChildItem $Out -Filter 't_*.*' | ForEach-Object FullName)
  if ($py -and $imgs.Count) { & $py core/render/sheet.py (Join-Path $Out 'contact_sheet.jpg') @imgs --cols 2 }
} finally { Pop-Location; Remove-Item -Recurse -Force $Film -ErrorAction SilentlyContinue }
Write-Host "Stills in $Out. Compare with examples\character_scene_examples\expected_output\: same face construction, no headphones on the Narrator, feet on the floor, shadows match the sun, the pillar occludes."
