import sys, re, requests, html as H
sys.stdout.reconfigure(encoding='utf-8')
def get(u):
    r = requests.get(u, headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}, timeout=25)
    return r.status_code, r.text
def text(h):
    h = re.sub(r'<script[\\s\\S]*?</script>', ' ', h)
    h = re.sub(r'<style[\\s\\S]*?</style>', ' ', h)
    h = re.sub(r'<[^>]+>', ' ', h)
    return re.sub(r'\\s+', ' ', H.unescape(h))
u = 'https://www.reuters.com/5f374b32b07b/markets/commodities/gold-gains-dollar-dip-safe-haven-appeal-2024-01-12/'
st, h = get(u)
t = text(h)
print(st, len(t))
print(t[:1500])
