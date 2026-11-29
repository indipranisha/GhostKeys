[CmdletBinding()]
param(
    [ValidateSet('Install', 'Check')]
    [string]$Mode = 'Install'
)

$ErrorActionPreference = 'Stop'
$ProjectName = 'SSH HID Keyboard'

function Write-Section([string]$Name) {
    Write-Host "`n== $Name ==" -ForegroundColor Cyan
}

function Test-Administrator {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = [Security.Principal.WindowsPrincipal]::new($identity)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

function Get-PythonCommand {
    if (Get-Command py -ErrorAction SilentlyContinue) { return @('py', '-3') }
    if (Get-Command python -ErrorAction SilentlyContinue) { return @('python') }
    return $null
}

function Invoke-Python([string[]]$Arguments) {
    $python = Get-PythonCommand
    if (-not $python) { throw 'Python is not installed or is not on PATH.' }
    $executable = $python[0]
    $prefix = @()
    if ($python.Count -gt 1) { $prefix = $python[1..($python.Count - 1)] }
    & $executable @prefix @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Python command failed with exit code $LASTEXITCODE." }
}

function Test-PythonRuntime {
    try {
        Invoke-Python @('-c', 'import sys, tkinter, venv; assert sys.version_info >= (3, 10)')
        return $true
    } catch { return $false }
}

function Test-NetworkReady {
    $up = Get-NetAdapter -ErrorAction SilentlyContinue | Where-Object Status -eq 'Up'
    $route = Get-NetRoute -DestinationPrefix '0.0.0.0/0' -ErrorAction SilentlyContinue
    $dns = Resolve-DnsName github.com -ErrorAction SilentlyContinue
    return [bool]($up -and $route -and $dns)
}

Write-Section 'System'
$os = Get-CimInstance Win32_OperatingSystem
Write-Host "OS: $($os.Caption) $($os.Version)"
Write-Host "Architecture: $env:PROCESSOR_ARCHITECTURE"
Write-Host "PowerShell: $($PSVersionTable.PSVersion)"

Write-Section 'Detected network hardware'
$networkDevices = Get-PnpDevice -Class Net -PresentOnly -ErrorAction SilentlyContinue |
    Sort-Object FriendlyName
$networkDevices | Select-Object Status, FriendlyName, InstanceId | Format-Table -AutoSize
Get-NetAdapter -IncludeHidden -ErrorAction SilentlyContinue |
    Select-Object Name, InterfaceDescription, Status, LinkSpeed, MacAddress |
    Format-Table -AutoSize

$problemDevices = @($networkDevices | Where-Object Status -ne 'OK')
if ($problemDevices.Count -gt 0) {
    Write-Warning 'One or more network devices do not have a working driver. Device details are shown above.'
}

if ($Mode -eq 'Check') {
    Write-Section 'Dependency check'
    $failed = $false
    if (Test-PythonRuntime) { Write-Host 'PASS: Python 3.10+, Tk and venv' } else { Write-Host 'FAIL: Python 3.10+, Tk or venv'; $failed = $true }
    if (Get-Command ssh.exe -ErrorAction SilentlyContinue) { Write-Host 'PASS: OpenSSH Client' } else { Write-Host 'FAIL: OpenSSH Client'; $failed = $true }
    if (Test-NetworkReady) { Write-Host 'PASS: adapter, route and DNS' } else { Write-Host 'FAIL: adapter, route or DNS'; $failed = $true }
    try { Invoke-WebRequest -Uri 'https://github.com/' -Method Head -TimeoutSec 10 -UseBasicParsing | Out-Null; Write-Host 'PASS: HTTPS to GitHub' } catch { Write-Host 'FAIL: HTTPS to GitHub'; $failed = $true }
    if ($problemDevices.Count -gt 0) { $failed = $true }
    if ($failed) { exit 1 }
    exit 0
}

if (-not (Test-Administrator)) {
    throw 'Run PowerShell as Administrator, then run setup.ps1 again.'
}
if (-not (Test-NetworkReady)) {
    throw 'No usable network path exists. Connect Ethernet, Wi-Fi or USB phone tethering, then run setup.ps1 again.'
}

Write-Section 'Refresh Plug and Play devices'
& pnputil.exe /scan-devices
if ($LASTEXITCODE -ne 0) { throw 'Windows could not rescan Plug and Play devices.' }

Write-Section 'OpenSSH Client'
$sshCapability = Get-WindowsCapability -Online -Name 'OpenSSH.Client~~~~0.0.1.0'
if ($sshCapability.State -ne 'Installed') {
    Add-WindowsCapability -Online -Name 'OpenSSH.Client~~~~0.0.1.0' | Out-Host
}

Write-Section 'Python and Tk'
if (-not (Test-PythonRuntime)) {
    if (-not (Get-Command winget.exe -ErrorAction SilentlyContinue)) {
        throw 'Python 3.10+ with Tk is missing and WinGet is unavailable. Install the current 64-bit Python from python.org, then rerun.'
    }
    & winget.exe install --exact --id Python.Python.3.14 --accept-package-agreements --accept-source-agreements
    if ($LASTEXITCODE -ne 0) { throw 'WinGet could not install Python.' }
    $machinePath = [Environment]::GetEnvironmentVariable('Path', 'Machine')
    $userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
    $env:Path = "$machinePath;$userPath"
}

Write-Section 'Driver validation'
$networkDevices = Get-PnpDevice -Class Net -PresentOnly -ErrorAction SilentlyContinue
$problemDevices = @($networkDevices | Where-Object Status -ne 'OK')
if ($problemDevices.Count -gt 0) {
    $problemDevices | Select-Object Status, FriendlyName, InstanceId | Format-Table -AutoSize
    Write-Warning 'Windows has detected network hardware without a working driver. Open Settings > Windows Update > Advanced options > Optional updates > Driver updates, install the offered network driver, restart, and rerun setup.ps1.'
    exit 2
}

Write-Section 'Final validation'
if (-not (Test-PythonRuntime)) { throw 'Python, Tk or venv validation failed. Restart PowerShell and rerun setup.ps1.' }
if (-not (Get-Command ssh.exe -ErrorAction SilentlyContinue)) { throw 'OpenSSH Client validation failed.' }
if (-not (Test-NetworkReady)) { throw 'Network route or DNS validation failed.' }
Invoke-WebRequest -Uri 'https://github.com/' -Method Head -TimeoutSec 10 -UseBasicParsing | Out-Null
Write-Host "$ProjectName prerequisites are ready." -ForegroundColor Green

