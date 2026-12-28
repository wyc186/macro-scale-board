import urllib.request,re,sys
sys.stdout.reconfigure(encoding='utf-8')
h=urllib.request.urlopen('https://wyc186.github.io/macro-scale-board/kb.html?v=fill2',timeout=40).read().decode('utf-8')
i=h.find('数据自检')
print(h[i-100:i+800].replace('<',' <')[:800])
print('has 2026-12-28 dxy row?', '美元指数' in h and '2026-12-28' in h)
