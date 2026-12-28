import urllib.request,sys
sys.stdout.reconfigure(encoding='utf-8')
h=urllib.request.urlopen('https://wyc186.github.io/macro-scale-board/kb.html?v=soft1',timeout=40).read().decode('utf-8')
print('soft live:', '暂不据此降级' in h and '不显著（有效 n≈1）' not in h)
print('观察期 item:', '观察期，不降级' in h)
