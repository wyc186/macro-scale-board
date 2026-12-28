import urllib.request,json,sys
sys.stdout.reconfigure(encoding='utf-8')
h=urllib.request.urlopen('https://wyc186.github.io/macro-scale-board/kb.html?v=fill1',timeout=40).read().decode('utf-8')
print('board 异常 0:', '异常 0 项' in h)
d=json.loads(urllib.request.urlopen('https://raw.githubusercontent.com/wyc186/macro-scale-board/main/macro-scale/outputs/kp/data_check.json',timeout=40).read().decode('utf-8'))
bad=[x['name'] for x in d['items'] if x['status'] not in ('OK','N/A')]
print('bad items:',bad)
print([ (x['name'],x['last'],x['status']) for x in d['items'] if x['name'] in ('美元指数','南华/商品价格指数','标普500(US_INX)')])
