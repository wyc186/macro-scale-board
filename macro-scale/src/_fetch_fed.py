import sys, re, requests, html as H
sys.stdout.reconfigure(encoding='utf-8')
r = requests.get('https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm', headers={'User-Agent':'Mozilla/5.0'}, timeout=25)
h = r.text
ps = re.findall(r'<p[^>]*>(.*?)</p>', h, flags=re.S)
out = [H.unescape(re.sub(r'<[^>]+>','',p)).strip() for p in ps]
out = [t for t in out if len(t) > 80]
print(r.status_code)
for t in out[:4]: print('-', t[:500])
