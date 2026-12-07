# Starts the model server on this PC and a public Cloudflare tunnel to it, then prints the address
# to give the web page (hosted on Vercel). Close this window (or press Ctrl+C) to stop both.
#
#   powershell -ExecutionPolicy Bypass -File scripts\start_web_demo.ps1
#
param(
    [string]$Python = 'D:\conda-envs\qwen-asr\python.exe',
    [string]$Cloudflared = 'D:\tools\cloudflared\cloudflared.exe',
    [string]$Page = '',   # the Vercel page URL, e.g. https://whisper-cantonese-cs.vercel.app
    [int]$Port = 8000
)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$log = Join-Path $env:TEMP 'cloudflared_demo.log'

$env:HF_HOME = 'D:\hf_home'; $env:PYTHONUTF8 = '1'; $env:PYTHONIOENCODING = 'utf-8'; $env:HF_HUB_OFFLINE = '1'

Write-Host 'Starting the model server (about 10 s to load the models)...'
$api = Start-Process -FilePath $Python -ArgumentList @('demo_api.py', '--port', $Port) `
    -WorkingDirectory (Join-Path $root 'scripts') -PassThru -NoNewWindow
do { Start-Sleep 1; try { $ok = (Invoke-RestMethod "http://127.0.0.1:$Port/api/health").ok } catch { $ok = $false } }
until ($ok -or $api.HasExited)
if ($api.HasExited) { throw 'The model server stopped while loading. Is the GPU busy?' }

Write-Host 'Opening the tunnel...'
Remove-Item $log -ErrorAction SilentlyContinue
$tun = Start-Process -FilePath $Cloudflared -ArgumentList @('tunnel', '--no-autoupdate', '--logfile', $log, '--url', "http://127.0.0.1:$Port") `
    -PassThru -WindowStyle Hidden
$url = $null
for ($i = 0; $i -lt 60 -and -not $url; $i++) {
    Start-Sleep 1
    if (Test-Path $log) { $url = (Select-String -Path $log -Pattern 'https://[a-z0-9-]+\.trycloudflare\.com' | Select-Object -First 1).Matches.Value }
}
if (-not $url) { Stop-Process $api, $tun -ErrorAction SilentlyContinue; throw 'No tunnel address after 60 s.' }

Write-Host ''
Write-Host "Model server address: $url" -ForegroundColor Green
if ($Page) { Write-Host "Open on the Mac:      $($Page.TrimEnd('/'))/?api=$url" -ForegroundColor Green }
else { Write-Host 'On the Mac, open the Vercel page and paste this address under "Model server" (or add ?api=<address>).' }
Write-Host 'The address can take ~30 s to start working. Leave this window open; Ctrl+C stops everything.'
try { Wait-Process -Id $api.Id } finally { Stop-Process -Id $api.Id, $tun.Id -ErrorAction SilentlyContinue }
