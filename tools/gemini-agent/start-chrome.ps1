# Start the agent's Chrome window with DevTools.
# Chrome 136+ ignores --remote-debugging-port on the everyday profile, so this
# uses tools/gemini-agent/.user-data. Your everyday Chrome can stay open.
$ErrorActionPreference = "Stop"
$port = 9222
$cdp = "http://127.0.0.1:$port/json/version"
$agentRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$userData = Join-Path $agentRoot ".user-data"
New-Item -ItemType Directory -Force -Path $userData | Out-Null

function Test-Cdp {
    try {
        Invoke-WebRequest -Uri $cdp -UseBasicParsing -TimeoutSec 2 | Out-Null
        return $true
    } catch {
        return $false
    }
}

if (Test-Cdp) {
    Write-Host "Agent Chrome DevTools already listening on port $port. You can run the agent."
    exit 0
}

$exe = Join-Path $env:ProgramFiles "Google\Chrome\Application\chrome.exe"
if (-not (Test-Path $exe)) {
    $exe = Join-Path ${env:ProgramFiles(x86)} "Google\Chrome\Application\chrome.exe"
}
if (-not (Test-Path $exe)) {
    Write-Host "chrome.exe not found. Install Google Chrome, then re-run this script."
    exit 1
}

Start-Process -FilePath $exe -ArgumentList @(
    "--remote-debugging-port=$port",
    "--remote-allow-origins=*",
    "--user-data-dir=$userData",
    "--no-first-run",
    "--no-default-browser-check"
)
Start-Sleep -Seconds 3
if (Test-Cdp) {
    Write-Host "Agent Chrome started with DevTools on port $port. Sign in to Google in that window, then run the agent."
    exit 0
}

Write-Host "Agent Chrome started but DevTools is not listening on port $port. Close the agent window and try again."
exit 1
