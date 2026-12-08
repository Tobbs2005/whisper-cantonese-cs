# Starts the model server on this PC and a public Cloudflare tunnel to it, then saves the tunnel address
# to a GitHub gist that the web page (hosted on Vercel) reads, so the page always finds the PC.
# Close this window (or press Ctrl+C) to stop both. Needs the GitHub CLI (gh) to be logged in.
#
#   powershell -ExecutionPolicy Bypass -File scripts\start_web_demo.ps1
#
param(
    [string]$Python = 'D:\conda-envs\qwen-asr\python.exe',
    [string]$Cloudflared = 'D:\tools\cloudflared\cloudflared.exe',
    [string]$Page = 'https://whisper-cantonese-cs-web.vercel.app',   # the Vercel page
    [string]$Gist = '95a5ee8819c8f3a929262b51d5ecbf3b',             # gist holding demo_server.json
    [int]$Port = 8000
)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$log = Join-Path $env:TEMP 'cloudflared_demo.log'

function Publish-Address([string]$Address) {
    # Write {"api": "<address>"} into the gist; the page reads it from there.
    $content = @{ api = $Address; updated = (Get-Date).ToUniversalTime().ToString('o') } | ConvertTo-Json -Compress
    $body = @{ files = @{ 'demo_server.json' = @{ content = $content } } } | ConvertTo-Json -Depth 5 -Compress
    $tmp = New-TemporaryFile
    try { [IO.File]::WriteAllText($tmp, $body); gh api -X PATCH "gists/$Gist" --input $tmp.FullName --silent; $LASTEXITCODE -eq 0 }
    finally { Remove-Item $tmp -ErrorAction SilentlyContinue }
}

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
for ($i = 0; $i -lt 180 -and -not $url; $i++) {
    Start-Sleep 1
    if (Test-Path $log) { $url = (Select-String -Path $log -Pattern 'https://[a-z0-9-]+\.trycloudflare\.com' | Select-Object -First 1).Matches.Value }
}
if (-not $url) { Stop-Process $api, $tun -ErrorAction SilentlyContinue; throw 'No tunnel address after 180 s.' }

Write-Host ''
Write-Host "Model server address: $url" -ForegroundColor Green
if (Publish-Address $url) { Write-Host 'Saved the address to the gist; the page picks it up within about a minute.' }
else { Write-Warning "Could not update the gist (is gh logged in?). Use the link below instead." }
Write-Host "Open on the Mac:      $($Page.TrimEnd('/'))" -ForegroundColor Green
Write-Host "  (direct link, skips the gist: $($Page.TrimEnd('/'))/?api=$url)"
Write-Host 'Leave this window open; Ctrl+C stops everything.'
try { Wait-Process -Id $api.Id }
finally {
    Stop-Process -Id $api.Id, $tun.Id -ErrorAction SilentlyContinue
    Publish-Address '' | Out-Null   # tell the page the PC is off
}
