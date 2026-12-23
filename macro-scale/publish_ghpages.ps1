# copy kb.html + index.html into repo, commit+tag, push, enable Pages
param(
  [string]$Owner = "wyc186",
  [string]$Repo = "macro-scale-board",
  [string]$Branch = "main",
  [string]$Message = ""
)
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$html = Join-Path $root "outputs\kb.html"
$idx  = Join-Path $root "outputs\index.html"
$tokFile = Join-Path $env:USERPROFILE ".config\macro-scale\gh_token.txt"
$token = $env:GH_TOKEN
if (-not $token -and (Test-Path $tokFile)) { $token = (Get-Content $tokFile -Raw).Trim() }
if (-not $token) { Write-Error "no GH_TOKEN"; exit 1 }
$env:GIT_TERMINAL_PROMPT = "0"
$tmp = Join-Path $env:TEMP ("ghpages_" + [guid]::NewGuid().ToString("N").Substring(0,8))
$remote = "https://x-access-token:$token@github.com/$Owner/$Repo.git"
git clone --quiet $remote $tmp 2>&1 | Out-Null
if (-not (Test-Path (Join-Path $tmp ".git"))) {
  New-Item -ItemType Directory -Path $tmp -Force | Out-Null
  Push-Location $tmp; git init -b $Branch | Out-Null; git remote add origin $remote; Pop-Location
}
Push-Location $tmp
git checkout -B $Branch 2>$null | Out-Null
Copy-Item $html (Join-Path $tmp "kb.html") -Force
if (Test-Path $idx) { Copy-Item $idx (Join-Path $tmp "index.html") -Force }
git config user.name "QClaw Dashboard"
git config user.email "dashboard@qclaw.dev"
git add -A
if (-not $Message) { $Message = "update board " + (Get-Date -Format "yyyy-MM-dd HH:mm") }
git commit -m $Message 2>&1 | Out-Null
$tag = "snapshot-" + (Get-Date -Format "yyyyMMdd-HHmmss")
git tag -a $tag -m $Message 2>&1 | Out-Null
$push = git push origin $Branch 2>&1 | Out-String
git push origin $tag 2>&1 | Out-Null
Pop-Location
Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue
if ($push -match "fatal|rejected") { "PUSH ERR: " + $push.Substring(0,[Math]::Min(300,$push.Length)) } else { "pushed $Branch + tag $tag" }
$url = "https://$Owner.github.io/$Repo/kb.html"
$url | Set-Content (Join-Path $root "PUBLIC_LINK.txt") -Encoding UTF8
Write-Output "url: $url"
