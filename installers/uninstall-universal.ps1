# Remove installed copies of yt-longform (backed up first; links are removed without touching the canonical package).
param([string[]]$Agents = @(), [switch]$Force)
& (Join-Path $PSScriptRoot 'install-universal.ps1') -Mode uninstall -Agents $Agents -Force:$Force
exit $LASTEXITCODE
