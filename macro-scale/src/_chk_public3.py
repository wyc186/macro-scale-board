import urllib.request, re, sys
sys.stdout.reconfigure(encoding='utf-8')
h = urllib.request.urlopen('https://wyc186.github.io/macro-scale-board/kb.html?z=1', timeout=40).read().decode('utf-8')
print('len', len(h), 'autoplay:', 'ovhplay' in h)
print('gen', re.search(r'生成于 (\d{4}-\d{2}-\d{2})', h).group(1))
