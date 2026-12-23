import urllib.request, re, sys
sys.stdout.reconfigure(encoding='utf-8')
h = urllib.request.urlopen('https://wyc186.github.io/macro-scale-board/kb.html', timeout=40).read().decode('utf-8')
print('len', len(h))
m = re.search(r'生成于 (\d{4}-\d{2}-\d{2})', h); print('generated', m.group(1) if m else None)
print('has R array:', '"R": [' in h)
print('has total T3:', '"total": -0.82' in h)
