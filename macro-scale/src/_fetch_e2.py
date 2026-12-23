import sys, re, requests, html as H
sys.stdout.reconfigure(encoding='utf-8')
u = 'https://www.reuters.com/5f374b32b07b/markets/commodities/gold-gains-dollar-dip-safe-haven-appeal-2024-01-12/'
r = requests.get(u, headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}, timeout=25)
h = r.text
ps = re.findall(r'<p[^>]*>(.*?)</p>', h, flags=re.S)
out = []
for p in ps:
    t = re.sub(r'<[^>]+>', '', p)
    t = H.unescape(t).strip()
    if len(t) > 40:
        out.append(t)
print('paras', len(out))
print(' '.join(out[:8])[:1600])
