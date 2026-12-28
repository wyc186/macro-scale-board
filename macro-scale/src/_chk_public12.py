import urllib.request,sys
sys.stdout.reconfigure(encoding='utf-8')
h=urllib.request.urlopen('https://wyc186.github.io/macro-scale-board/kb.html?v=fill3',timeout=40).read().decode('utf-8')
for t in ['自检','异常','美元指数','12-28']:
    print(t, h.count(t))
i=h.find('异常'); print(h[i-200:i+200].replace('\n',' ')[:400])
