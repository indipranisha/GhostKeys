[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$identity = [Security.Principal.WindowsIdentity]::GetCurrent()
$principal = [Security.Principal.WindowsPrincipal]::new($identity)
if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'Run PowerShell as Administrator to install the Windows receiver.'
}
$sourceDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$pythonCommand = if (Get-Command py -ErrorAction SilentlyContinue) { @('py', '-3') } elseif (Get-Command python -ErrorAction SilentlyContinue) { @('python') } else { $null }
if (-not $pythonCommand) {
    throw 'Install Python 3.11+ with Tk from python.org, reopen PowerShell, then rerun this installer.'
}
$pythonExe = $pythonCommand[0]
$pythonPrefix = @()
if ($pythonCommand.Count -gt 1) { $pythonPrefix = $pythonCommand[1..($pythonCommand.Count - 1)] }
& $pythonExe @pythonPrefix -c 'import sys, tkinter, venv; assert sys.version_info >= (3,11)'
if ($LASTEXITCODE -ne 0) { throw 'Python 3.11+, Tk and venv are required.' }

$capability = Get-WindowsCapability -Online -Name 'OpenSSH.Server~~~~0.0.1.0'
if ($capability.State -ne 'Installed') {
    Add-WindowsCapability -Online -Name 'OpenSSH.Server~~~~0.0.1.0' | Out-Host
}
Set-Service -Name sshd -StartupType Automatic
Start-Service -Name sshd -ErrorAction SilentlyContinue
if ((Get-Service sshd).Status -ne 'Running') { throw 'The Windows SSH server did not start.' }

$appDir = Join-Path $env:LOCALAPPDATA 'Programs\SSH HID Keyboard Receiver'
New-Item -ItemType Directory -Force -Path $appDir | Out-Null
$existingRuntime = Join-Path $appDir '.venv\Scripts\python.exe'
if (Test-Path $existingRuntime) {
    & $existingRuntime -c 'import sys; assert sys.version_info >= (3,11)'
    if ($LASTEXITCODE -ne 0) { throw 'Existing app virtual environment requires Python 3.11+. Quit GhostKeys, back up and rename only .venv, then rerun this installer; keep app settings and credential storage.' }
}

foreach ($file in @('app_support.py', 'usage_metrics.py', 'analytics-stream.json', 'common.py', 'receiver.py', 'batch_playback.py', 'receiver_settings.py', 'backend.py', 'tray.py', 'desktop.py', 'ui.py','launch.py','update_check.py', 'native_tooltip.py', 'brand.py', 'app_instance.py', 'ghostkeys-logo.png', 'ghostkeys-logo.svg', 'network.py', 'updater.py', 'button_icons.py', 'lucide_icons.py', 'app-icon.ico', 'LICENSE', 'NOTICE', 'THIRD_PARTY_NOTICES.md', 'ICON_SOURCES.json', 'requirements-app.txt', 'requirements-constraints.txt', 'README.md', 'RELEASE_2.4.0.md','RELEASE_2.3.1.md','RELEASE_2.3.0.md','BATCH_PROTOCOL.md', 'BATCH_BUILD_REPORT.md', 'IOS_HARDWARE_TESTING.md', 'HUMANISED_BATCH.md', 'INSTALLATION.md', 'TEST_REPORT.md', 'CHANGELOG.md', 'VERSION')) {
    Copy-Item -Force (Join-Path $sourceDir $file) (Join-Path $appDir $file)
}
Get-ChildItem -Path $sourceDir -Filter '*.md' -File | Copy-Item -Destination $appDir -Force

$venvDir = Join-Path $appDir '.venv'
if (-not (Test-Path (Join-Path $venvDir 'Scripts\python.exe'))) {
    & $pythonExe @pythonPrefix -m venv $venvDir
    if ($LASTEXITCODE -ne 0) { throw 'Could not create the receiver virtual environment.' }
}
$launcher = Join-Path $appDir 'ssh-hid-receiver.cmd'
$venvPython = Join-Path $venvDir 'Scripts\python.exe'
$receiver = Join-Path $appDir 'receiver.py'
Set-Content -Encoding ASCII -Path $launcher -Value "@echo off`r`n`"$venvPython`" `"$receiver`" %*`r`n"
Write-Host "Installed. Launch the receiver from the interactive desktop with:`n  & `"$launcher`"" -ForegroundColor Green

& $venvPython -m pip install --upgrade --upgrade-strategy eager -r (Join-Path $appDir 'requirements-app.txt')
if ($LASTEXITCODE -ne 0) { throw 'Application dependency installation failed.' }
& $venvPython (Join-Path $appDir 'desktop.py') $appDir receiver.py receiver
if ($LASTEXITCODE -ne 0) { throw 'Desktop shortcut installation failed.' }

& $venvPython (Join-Path $appDir 'updater.py') --register $sourceDir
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
