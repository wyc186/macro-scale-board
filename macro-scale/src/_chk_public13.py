import urllib.request,sys
sys.stdout.reconfigure(encoding='utf-8')
h=urllib.request.urlopen('https://wyc186.github.io/macro-scale-board/kb.html?v=chart1',timeout=40).read().decode('utf-8')
print('new chart live:', 'buildOv1000' in h and 'zz1000' in h and 'id="ov1000"' in h)
