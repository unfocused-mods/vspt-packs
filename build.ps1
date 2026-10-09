# Builds the pack: every sheet to maps, then the mod through vspt-pack, checked against Conquest's own textures.
# Needs vspt-pack.exe in tools/vspt-pack/ (from the material kit) or on the PATH.
param([switch]$Zip, [string]$Game = $(if ($env:VINTAGE_STORY) { $env:VINTAGE_STORY } else { '' }))
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
python tools/vsmat/vsmat.py build --all
if ($LASTEXITCODE -ne 0) { throw 'Some sheets did not build.' }
$pack = if (Test-Path tools/vspt-pack/vspt-pack.exe) { 'tools/vspt-pack/vspt-pack.exe' } else { 'vspt-pack' }
$packArgs = @($(if ($Zip) { 'zip' } else { 'build' }), 'pack', '--with', 'conquest')
if ($Game) { $packArgs += @('--game', $Game) }
& $pack @packArgs
