import urllib.request, sys
sys.stdout.reconfigure(encoding='utf-8')
h=urllib.request.urlopen('https://wyc186.github.io/macro-scale-board/kb.html?t2=1',timeout=40).read().decode('utf-8')
print('overlap text', '重叠校正' in h, '| issue gone', 'T2 走前样本重叠' not in h)
i=h.find('重叠校正'); print(h[i:i+200])
