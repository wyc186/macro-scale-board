import urllib.request,re,sys
sys.stdout.reconfigure(encoding='utf-8')
h=urllib.request.urlopen('https://wyc186.github.io/macro-scale-board/kb.html?w=3',timeout=40).read().decode('utf-8')
m=re.search(r'id="ovR">([0-9.]+)',h)
print('len',len(h),'R',m.group(1) if m else None)
print('has 0.649', '0.649' in h, '0.64', '>0.64<' in h)
print(re.search(r'生成于 (\d{4}-\d{2}-\d{2})',h).group(1))
