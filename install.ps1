[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$SourceDir = Split-Path -Parent $MyInvocation.MyCommand.Path
& (Join-Path $SourceDir 'setup.ps1') -Mode Install
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$AppDir = Join-Path $env:LOCALAPPDATA 'Programs\SSH HID Keyboard'
$BinDir = Join-Path $env:LOCALAPPDATA 'Programs\SSH HID Keyboard\bin'
New-Item -ItemType Directory -Force -Path $AppDir, $BinDir | Out-Null

$existingRuntime = Join-Path $AppDir '.venv\Scripts\python.exe'
if (Test-Path $existingRuntime) {
    & $existingRuntime -c 'import sys; assert sys.version_info >= (3,11)'
    if ($LASTEXITCODE -ne 0) { throw 'Existing app virtual environment requires Python 3.11+. Quit GhostKeys, back up and rename only .venv, then rerun this installer; keep app settings and credential storage.' }
}

$files = @(
    'usage_metrics.py','app_support.py','common.py','analytics-stream.json','CONTROLS_AND_PROFILES.md','ERROR_CODES.md','SHORTCUTS.md','googleanaytics.md','CROSS_PLATFORM_VALIDATION.md', 'linux_sender.py', 'batch_sender.py', 'tray.py', 'connection.py', 'desktop.py', 'ui.py','launch.py','update_check.py', 'native_tooltip.py', 'brand.py', 'app_instance.py', 'ghostkeys-logo.png', 'ghostkeys-logo.svg', 'network.py', 'updater.py', 'button_icons.py', 'lucide_icons.py', 'app-icon.ico', 'LICENSE', 'NOTICE', 'THIRD_PARTY_NOTICES.md', 'ICON_SOURCES.json', 'requirements-app.txt', 'requirements-constraints.txt', 'README.md', 'RELEASE_2.4.0.md','RELEASE_2.3.1.md','RELEASE_2.3.0.md','BATCH_PROTOCOL.md', 'BATCH_BUILD_REPORT.md', 'IOS_HARDWARE_TESTING.md', 'HUMANISED_BATCH.md', 'INSTALLATION.md', 'TEST_REPORT.md', 'CHANGELOG.md', 'VERSION',
    'requirements-windows.txt', 'setup.ps1'
)
foreach ($file in $files) {
    Copy-Item -Force (Join-Path $SourceDir $file) (Join-Path $AppDir $file)
}

Get-ChildItem -Path $SourceDir -Filter '*.md' -File | Copy-Item -Destination $AppDir -Force

$python = if (Get-Command py -ErrorAction SilentlyContinue) { @('py', '-3') } else { @('python') }
$pythonExe = $python[0]
$pythonPrefix = @()
if ($python.Count -gt 1) { $pythonPrefix = $python[1..($python.Count - 1)] }
$venvDir = Join-Path $AppDir '.venv'
if (-not (Test-Path (Join-Path $venvDir 'Scripts\python.exe'))) {
    & $pythonExe @pythonPrefix -m venv $venvDir
    if ($LASTEXITCODE -ne 0) { throw 'Could not create the application virtual environment.' }
}

$launcher = Join-Path $BinDir 'ssh-hid-keyboard.cmd'
$venvPython = Join-Path $venvDir 'Scripts\python.exe'
$sender = Join-Path $AppDir 'linux_sender.py'
Set-Content -Encoding ASCII -Path $launcher -Value "@echo off`r`n`"$venvPython`" `"$sender`" %*`r`n"

$userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
$pathParts = @($userPath -split ';' | Where-Object { $_ })
if ($BinDir -notin $pathParts) {
    [Environment]::SetEnvironmentVariable('Path', (($pathParts + $BinDir) -join ';'), 'User')
}

Write-Host "`nInstalled. Launch now with:`n  `"$launcher`"" -ForegroundColor Green
Write-Host 'New terminals can launch it with: ssh-hid-keyboard'


& $venvPython -m pip install --upgrade --upgrade-strategy eager -r (Join-Path $AppDir 'requirements-app.txt')
if ($LASTEXITCODE -ne 0) { throw 'Application dependency installation failed.' }
& $venvPython (Join-Path $AppDir 'desktop.py') $AppDir linux_sender.py sender
if ($LASTEXITCODE -ne 0) { throw 'Desktop shortcut installation failed.' }

& $venvPython (Join-Path $AppDir 'updater.py') --register $SourceDir
if ($LASTEXITCODE -ne 0) { throw 'Could not register update source.' }

# Bundle the new offline help with the installed application.
if ((Resolve-Path $SourceDir).Path -ne (Resolve-Path $AppDir).Path) {
    $helpSource = Join-Path $SourceDir 'docs\knowledgebase'
    if (Test-Path $helpSource) {
        $helpTarget = Join-Path $AppDir 'docs'
        New-Item -ItemType Directory -Force -Path $helpTarget | Out-Null
        Copy-Item -Path $helpSource -Destination $helpTarget -Recurse -Force
    }
}
