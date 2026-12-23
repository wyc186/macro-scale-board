import sys, re, requests, html as H
sys.stdout.reconfigure(encoding='utf-8')
r = requests.get('https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm', headers={'User-Agent':'Mozilla/5.0'}, timeout=25)
h = r.text
t = H.unescape(re.sub(r'<[^>]+>',' ', h))
t = re.sub(r'\s+',' ', t)
i = t.find('target range')
print(t[max(0,i-600):i+900])
