import sys, re, requests, html as H
sys.stdout.reconfigure(encoding='utf-8')
def paras(u):
    r = requests.get(u, headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}, timeout=25)
    h = r.text
    ps = re.findall(r'<p[^>]*>(.*?)</p>', h, flags=re.S)
    out = []
    for p in ps:
        t = H.unescape(re.sub(r'<[^>]+>','',p)).strip()
        if len(t) > 60: out.append(t)
    return r.status_code, out
for u in ['https://www.business-standard.com/markets/commodities/oil-prices-rise-as-tanker-attacks-in-west-asia-revive-supply-concerns-126121700090_1.html',
          'https://m.cnfin.com/dz-lb//zixun/20261217/4510307_1.html']:
    try:
        st, ps = paras(u)
        print('==', st, u[:80])
        for p in ps[:4]: print('  -', p[:320])
    except Exception as e:
        print('ERR', str(e)[:100])
