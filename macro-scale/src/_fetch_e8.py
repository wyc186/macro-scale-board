import sys, re, requests, html as H
sys.stdout.reconfigure(encoding='utf-8')
def first(u, n=3):
    r = requests.get(u, headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}, timeout=25)
    h = r.text
    ps = re.findall(r'<p[^>]*>(.*?)</p>', h, flags=re.S)
    out = []
    for p in ps:
        t = H.unescape(re.sub(r'<[^>]+>','',p)).strip()
        if len(t) > 80 and 'World' not in t[:30]: out.append(t)
    return r.status_code, out
for u in ['https://www.reuters.com/5f374b32b07b/markets/commodities/gold-vaults-3000-rush-safety-market-political-worry-2025-03-14/',
          'https://www.reuters.com/5f374b32b07b/markets/us/futures-rise-soft-landing-optimism-china-stimulus-2024-09-24/',
          'https://www.reuters.com/5f374b32b07b/markets/commodities/gold-enter-2024-with-sights-set-record-highs-2023-12-29/',
          'https://www.reuters.com/world/china/global-markets-tariffs-deadline-graphic-pix-2025-07-04/']:
    try:
        st, ps = first(u)
        print('==', st, u[:90])
        for p in ps[:3]: print('  -', p[:300])
    except Exception as e:
        print('ERR', str(e)[:80])
