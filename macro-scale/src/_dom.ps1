$edge = @("$env:ProgramFiles (x86)\Microsoft\Edge\Application\msedge.exe","$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
$out = "$env:TEMP\dom.html"
& $edge --headless=new --disable-gpu --virtual-time-budget=6000 --dump-dom "file:///C:/Users/LENOVO/Documents/deepseek-harness/default-workspace/research/macro-scale/outputs/kb.html" > $out 2>$null
(Get-Item $out).Length
