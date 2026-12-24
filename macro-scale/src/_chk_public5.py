import urllib.request, re, sys
sys.stdout.reconfigure(encoding='utf-8')
h=urllib.request.urlopen('https://wyc186.github.io/macro-scale-board/kb.html?m=1',timeout=40).read().decode('utf-8')
m=re.search(r'id="ovR">([^<]+)',h); d=re.search(r'id="ovD">([^<]+)',h); ds=re.search(r'id="ovDlab">([^<]+)',h)
print('R',m.group(1) if m else None,'D',d.group(1) if d else None, ds.group(1) if ds else None)
print('gen', re.search(r'生成于 ([0-9-]+)',h).group(1))
