import json, sys
sys.stdout.reconfigure(encoding='utf-8')
from config import RAW
meta = json.loads((RAW/'etf_pool.json').read_text(encoding='utf-8'))
names = meta['names']
for c in meta['codes']:
    print(c, names.get(c))
