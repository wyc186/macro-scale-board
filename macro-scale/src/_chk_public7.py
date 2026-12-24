import urllib.request,sys
sys.stdout.reconfigure(encoding='utf-8')
h=urllib.request.urlopen('https://wyc186.github.io/macro-scale-board/kb.html?v=todo1',timeout=40).read().decode('utf-8')
print('new issue live:', '重叠样本：T2 已校正，其余天平未校正' in h)
