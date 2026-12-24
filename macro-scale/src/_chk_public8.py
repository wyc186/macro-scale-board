import urllib.request,sys
sys.stdout.reconfigure(encoding='utf-8')
h=urllib.request.urlopen('https://wyc186.github.io/macro-scale-board/kb.html?v=ovall1',timeout=40).read().decode('utf-8')
print('all NW:', all(x in h for x in ['NW(3)','NW(24)','NW(60)']))
print('issue gone:', '重叠样本：T2 已校正' not in h)
