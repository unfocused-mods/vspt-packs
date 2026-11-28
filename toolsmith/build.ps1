# Builds the pack: every sheet to maps, then the mod through vspt-pack, checked against Toolsmith's own textures.
# Needs Toolsmith unpacked (or junctioned) at mod/ for the sheets, and vspt-pack.exe in tools/vspt-pack/ (from the
# material kit), in ../conquest/tools/vspt-pack/, or on the PATH.
param(
    [switch]$Zip,
    [string]$Game = $(if ($env:VINTAGE_STORY) { $env:VINTAGE_STORY } else { '' }),
    [string]$Mod = 'mod'   # Toolsmith for the check: the unpacked folder, or toolsmith_1.2.19.zip
)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
python tools/vsmat/vsmat.py build --all
if ($LASTEXITCODE -ne 0) { throw 'Some sheets did not build.' }
$pack = @('tools/vspt-pack/vspt-pack.exe', '../conquest/tools/vspt-pack/vspt-pack.exe') | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $pack) { $pack = 'vspt-pack' }
$packArgs = @($(if ($Zip) { 'zip' } else { 'build' }), 'pack', '--with', $Mod)
if ($Game) { $packArgs += @('--game', $Game) }
& $pack @packArgs
if ($LASTEXITCODE -ne 0) { throw "vspt-pack failed ($LASTEXITCODE)." }
