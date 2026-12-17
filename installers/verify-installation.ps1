# Verify every installed copy of yt-longform against the canonical SHA256_MANIFEST.txt.
param([string[]]$Agents = @())
& (Join-Path $PSScriptRoot 'install-universal.ps1') -Mode verify -Agents $Agents
exit $LASTEXITCODE
