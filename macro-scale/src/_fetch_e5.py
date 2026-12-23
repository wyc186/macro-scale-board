import sys, re, requests, html as H
sys.stdout.reconfigure(encoding='utf-8')
def paras(u):
    r = requests.get(u, headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}, timeout=25)
    h = r.text
    ps = re.findall(r'<p[^>]*>(.*?)</p>', h, flags=re.S)
    out = []
    for p in ps:
        t = re.sub(r'<[^>]+>', '', p); t = H.unescape(t).strip()
        if len(t) > 60: out.append(t)
    return r.status_code, out
for u in ['https://energynews.oedigital.com/mineral-resources/2026/12/16/copper-hits-20day-high-as-equities-rally',
          'https://www.thehindubusinessline.com/markets/gold/gold-muted-as-rate-hike-bets-weigh-us-inflation-report-in-focus/article71816360.ece']:
    try:
        st, ps = paras(u)
        print('==', st, u[:80])
        for p in ps[:4]: print('  -', p[:300])
    except Exception as e:
        print('ERR', str(e)[:100])
