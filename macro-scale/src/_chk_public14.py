import urllib.request,sys,re
sys.stdout.reconfigure(encoding='utf-8')
h=urllib.request.urlopen('https://wyc186.github.io/macro-scale-board/kb.html?v=datefix1',timeout=40).read().decode('utf-8')
i=h.find('class="date"'); print(h[i:i+90])
print('R', re.search(r'id="ovR">([^<]+)', h).group(1) if re.search(r'id="ovR">([^<]+)', h) else None)
