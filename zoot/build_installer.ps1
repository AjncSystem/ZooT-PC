# SPDX-License-Identifier: GPL-3.0-or-later
# Build NSIS installer for ZooT-PC
# Requires: NSIS 3.09+ (choco install nsis), portable package already built
# Usage: powershell -File zoot\build_installer.ps1 [-Version 1.01]

param(
    [string]$Version = '1.01'
)
$ErrorActionPreference = 'Stop'

$src = Split-Path -Parent $PSScriptRoot          # ...\ZooT-PC\src
$root = Split-Path -Parent $src                   # ...\ZooT-PC
$dist = Join-Path $root 'dist'
$portableZip = Join-Path $dist "ZooT-PC-v$Version.zip"
$portableDir = Join-Path $dist 'ZooT-PC'
$outInstaller = Join-Path $dist "ZooT-PC-Setup-$Version.exe"
$nsisScript = Join-Path $PSScriptRoot 'installer.nsi'
$nsisExe = 'C:\Program Files (x86)\NSIS\makensis.exe'

if (-not (Test-Path $portableZip)) {
    throw "Portable package not found: $portableZip. Run package.ps1 first."
}

if (-not (Test-Path $nsisExe)) {
    $nsisExe = (Get-Command makensis.exe -ErrorAction SilentlyContinue).Source
    if (-not $nsisExe) {
        throw "NSIS not found. Install with: choco install nsis"
    }
}

# Extract portable package to dist/ZooT-PC for installer to pick up files
if (Test-Path $portableDir) { Remove-Item -Recurse -Force $portableDir }
Expand-Archive -Path $portableZip -DestinationPath $dist

# Verify required files exist
$required = @(
    "ZooT.exe", "eden-cli.exe", "nx2_switches.txt", "README-ZooT.txt",
    "msvcp140.dll", "msvcp140_1.dll", "msvcp140_2.dll",
    "msvcp140_atomic_wait.dll", "msvcp140_codecvt_ids.dll",
    "vcruntime140.dll", "vcruntime140_1.dll"
)
foreach ($f in $required) {
    if (-not (Test-Path (Join-Path $portableDir $f))) {
        Write-Warning "Missing file in portable package: $f"
    }
}

# Copy license for installer license page
$licenseSrc = Join-Path $portableDir 'licenses\ZooT-PC-GPL-3.0.txt'
$licenseDst = Join-Path $PSScriptRoot 'licenses\ZooT-PC-GPL-3.0.txt'
if (Test-Path $licenseSrc) {
    Copy-Item $licenseSrc $licenseDst -Force
} else {
    Copy-Item (Join-Path $src 'LICENSE.txt') $licenseDst -Force
}

# Build installer
& $nsisExe `
    /DVERSION=$Version `
    /DOUTFILE=$outInstaller `
    $nsisScript

if ($LASTEXITCODE -ne 0) { throw "NSIS build failed" }

if (Test-Path $outInstaller) {
    $sizeMB = [math]::Round((Get-Item $outInstaller).Length / 1MB, 1)
    Write-Host "Installer created: $outInstaller ($sizeMB MB)"
} else {
    throw "Installer not found at expected path"
}

# Cleanup extracted portable dir (keep the zip)
Remove-Item -Recurse -Force $portableDir -ErrorAction SilentlyContinue