# 多天平看板公开链接：本地 http server + SSH 隧道（localhost.run），当前 URL 写进 PUBLIC_LINK.txt
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$out  = Join-Path $root "outputs"
$urlFile = Join-Path $root "PUBLIC_LINK.txt"
$log  = Join-Path $env:TEMP "dsh_dash_tunnel.log"

try {
  $srv = Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match "http\.server\s+8765" }
  if (-not $srv) {
    # 同理用 SW_HIDE 启动 http server，避免 python 控制台闪窗点亮屏幕
    $wsh = New-Object -ComObject WScript.Shell
    $null = $wsh.Run("python -m http.server 8765 --bind 127.0.0.1 --directory `"$out`"", 0, $false)
  }
  $u = $null
  if (Test-Path $log) {
    $m = Select-String -Path $log -Pattern "https://[0-9a-z]+\.app\.lhr\.life" -AllMatches -ErrorAction SilentlyContinue
    if ($m) { $u = $m.Matches[0].Value }
  }
  if (-not $u) {
    Get-CimInstance Win32_Process -Filter "Name='ssh.exe'" | Where-Object { $_.CommandLine -match "localhost\.run" } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
    Remove-Item $log -ErrorAction SilentlyContinue
    # 用 WScript.Shell.Run 的窗口模式 0 (SW_HIDE) 启动隧道，避免 cmd/conhost 闪出黑框；
    # cmd /c 仅用于把 stdout/stderr 合并重定向到 $log，供下次触发时解析 URL。
    $wsh = New-Object -ComObject WScript.Shell
    $null = $wsh.Run("cmd /c ssh -T -o StrictHostKeyChecking=no -o ServerAliveInterval=30 -R 80:127.0.0.1:8765 nokey@localhost.run > `"$log`" 2>&1", 0, $false)
    Start-Sleep -Seconds 15
    $m = Select-String -Path $log -Pattern "https://[0-9a-z]+\.app\.lhr\.life" -AllMatches -ErrorAction SilentlyContinue
    if ($m) { $u = $m.Matches[0].Value }
  }
  if ($u) { "$u/kb.html" | Set-Content $urlFile -Encoding UTF8 }
} catch {
  $_ | Out-File (Join-Path $env:TEMP "dsh_dash_publish_err.txt") -Append
}
