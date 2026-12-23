import json, pandas as pd
from pathlib import Path
from config import RAW, CACHE
meta = json.loads((RAW/'etf_pool.json').read_text(encoding='utf-8'))
print('pool size', len(meta['codes']), 'as_of', meta['as_of'], 'coverage', round(meta['coverage'],3))
names = meta['names']
for c in meta['codes'][:15]:
    print(' ', c, names.get(c))
files = sorted((RAW/'etf_shares').glob('*.pkl'))
print('share files', len(files), files[0].stem, files[-1].stem)
d = pd.read_pickle(files[-1])
print('share cols', d.columns.tolist(), 'rows', len(d))
print('date span', files[0].stem, files[-1].stem)
