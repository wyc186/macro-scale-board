import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
from config import RAW, CACHE
import glob, os
fs = sorted(glob.glob(str(RAW/'futures'/'*.pkl')))
print('n files', len(fs), os.path.basename(fs[0]))
d = pd.read_pickle(fs[0]); print('one file', d.index[0].date(), d.index[-1].date(), len(d))
print('config START?')
import config
print([x for x in dir(config) if 'START' in x], getattr(config,'START',None))
