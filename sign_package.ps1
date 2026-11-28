# SPDX-License-Identifier: GPL-3.0-or-later
# Sign ZooT-PC package files
# Usage: powershell -File sign_package.ps1 [-CertificateThumbprint "THUMB"] [-PackagePath "path\to\package.zip"] [-TimestampServer "http://timestamp.digicert.com"]

param(
    [string]$CertificateThumbprint = '',
    [string]$PackagePath = '',
    [string]$TimestampServer = 'http://timestamp.digicert.com',
    [string]$HashAlgorithm = 'sha256'
)

$ErrorActionPreference = 'Stop'

# Find signtool
$signtool = 'C:\Program Files (x86)\Windows Kits\10\bin\10.0.22621.0\x64\signtool.exe'
if (-not (Test-Path $signtool)) {
    # Try to find in other Windows SDK versions
    $sdkPath = 'C:\Program Files (x86)\Windows Kits\10\bin'
    if (Test-Path $sdkPath) {
        $versions = Get-ChildItem $sdkPath | Where-Object { $_.PSIsContainer } | Sort-Object Name -Descending
        foreach ($v in $versions) {
            $candidate = Join-Path $v.FullName 'x64\signtool.exe'
            if (Test-Path $candidate) {
                $signtool = $candidate
                break
            }
        }
    }
}

if (-not (Test-Path $signtool)) {
    # Try PATH
    $signtool = Get-Command signtool.exe -ErrorAction SilentlyContinue
    if (-not $signtool) {
        throw "signtool.exe not found. Install Windows SDK."
    }
    $signtool = $signtool.Source
}

Write-Host "Using signtool: $signtool"

# Determine certificate thumbprint
if (-not $CertificateThumbprint) {
    # Try to find a valid code signing certificate in the store
    $certs = Get-ChildItem Cert:\CurrentUser\My -CodeSigningCert -ErrorAction SilentlyContinue |
             Where-Object { $_.NotAfter -gt (Get-Date) } |
             Sort-Object NotAfter -Descending

    if ($certs.Count -eq 0) {
        throw "No valid code signing certificate found. Provide -CertificateThumbprint or install a certificate."
    }

    if ($certs.Count -eq 1) {
        $CertificateThumbprint = $certs[0].Thumbprint
        Write-Host "Using certificate: $($certs[0].Subject) (Thumbprint: $CertificateThumbprint)"
    } else {
        Write-Host "Multiple code signing certificates found:"
        for ($i = 0; $i -lt $certs.Count; $i++) {
            Write-Host "  [$i] $($certs[$i].Subject) - Thumbprint: $($certs[$i].Thumbprint) - Expires: $($certs[$i].NotAfter)"
        }
        $choice = Read-Host "Select certificate (0-$($certs.Count - 1))"
        if ($choice -match '^\d+$' -and [int]$choice -lt $certs.Count) {
            $CertificateThumbprint = $certs[[int]$choice].Thumbprint
        } else {
            throw "Invalid selection"
        }
    }
} else {
    # Verify the provided thumbprint exists
    $cert = Get-Item "Cert:\CurrentUser\My\$CertificateThumbprint" -ErrorAction SilentlyContinue
    if (-not $cert) {
        throw "Certificate with thumbprint $CertificateThumbprint not found in CurrentUser\My store"
    }
    Write-Host "Using certificate: $($cert.Subject) (Thumbprint: $CertificateThumbprint)"
}

# Determine package path
if (-not $PackagePath) {
    $distDir = Join-Path (Split-Path -Parent $PSScriptRoot) 'dist'
    $zips = Get-ChildItem $distDir -Filter 'ZooT-PC-v*.zip' | Sort-Object LastWriteTime -Descending
    if ($zips.Count -eq 0) {
        throw "No package zip found in $distDir"
    }
    $PackagePath = $zips[0].FullName
    Write-Host "Using package: $PackagePath"
}

if (-not (Test-Path $PackagePath)) {
    throw "Package not found: $PackagePath"
}

# Extract package to temp location
$tempDir = Join-Path $env:TEMP "ZooT-PC-Sign-$([guid]::NewGuid())"
New-Item -ItemType Directory -Force $tempDir | Out-Null
Write-Host "Extracting to: $tempDir"

Expand-Archive -Path $PackagePath -DestinationPath $tempDir -Force

# Find executables to sign
$exes = Get-ChildItem $tempDir -Recurse -Filter '*.exe' | Where-Object {
    $_.Name -in @('ZooT.exe', 'eden-cli.exe')
}

if ($exes.Count -eq 0) {
    throw "No executables found to sign in package"
}

Write-Host "Found $($exes.Count) executable(s) to sign"

# Sign each executable
$signed = 0
foreach ($exe in $exes) {
    Write-Host "Signing: $($exe.FullName)"

    $args = @(
        'sign',
        '/sha1', $CertificateThumbprint,
        '/tr', $TimestampServer,
        '/td', $HashAlgorithm,
        '/fd', $HashAlgorithm,
        '/v',
        $exe.FullName
    )

    $result = & $signtool @args
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  Signed successfully"
        $signed++
    } else {
        Write-Error "  Failed to sign: $result"
    }
}

if ($signed -eq 0) {
    throw "No files were signed successfully"
}

# Re-create the package
$newPackagePath = $PackagePath -replace '\.zip$', '-signed.zip'
if (Test-Path $newPackagePath) { Remove-Item $newPackagePath }

Write-Host "Creating signed package: $newPackagePath"
Compress-Archive -Path (Join-Path $tempDir '*') -DestinationPath $newPackagePath -Force

# Verify signatures
Write-Host "Verifying signatures..."
foreach ($exe in $exes) {
    $verifyArgs = @('verify', '/pa', '/v', $exe.FullName)
    $result = & $signtool @verifyArgs
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  Verified: $($exe.Name)"
    } else {
        Write-Warning "  Verification failed for $($exe.Name): $result"
    }
}

# Cleanup
Remove-Item -Recurse -Force $tempDir -ErrorAction SilentlyContinue

Write-Host "Done! Signed package: $newPackagePath"
Write-Host "To install certificate for verification: certutil -addstore TrustedPublisher $($certs[0].Thumbprint)"