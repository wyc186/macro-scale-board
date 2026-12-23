import sys, re, requests, html as H
sys.stdout.reconfigure(encoding='utf-8')
def paras(u, k=6, minlen=60):
    r = requests.get(u, headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}, timeout=25)
    h = r.text
    ps = re.findall(r'<p[^>]*>(.*?)</p>', h, flags=re.S)
    out = []
    for p in ps:
        t = re.sub(r'<[^>]+>', '', p); t = H.unescape(t).strip()
        if len(t) > minlen: out.append(t)
    return r.status_code, out
for u in ['https://www.jpmorgan.com/insights/markets-and-economy/economy/december-2026-federal-reserve-raises-rates-25-basis-points',
          'https://www.usnews.com/news/world/articles/2026-06-07/trump-says-new-israel-iran-strikes-wont-affect-peace-deal',
          'https://www.reuters.com/5f374b32b07b/markets/commodities/chinas-steel-sector-looks-little-healthier-or-does-it-russell-2024-06-18/']:
    try:
        st, ps = paras(u)
        print('==', st, u[:90], 'paras', len(ps))
        for p in ps[:5]: print('  -', p[:280])
    except Exception as e:
        print('ERR', u[:60], str(e)[:100])
