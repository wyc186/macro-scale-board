import sys
sys.stdout.reconfigure(encoding='utf-8')
from config import RAW
import pandas as pd
files = sorted((RAW/'etf_shares').glob('*.pkl'))
print('last files:', [f.stem for f in files[-5:]])
for f in files[-3:]:
    d = pd.read_pickle(f)
    print(f.stem, d.shape)
