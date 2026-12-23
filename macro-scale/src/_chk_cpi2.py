import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
for f in ["cpi_yoy","ppi_yoy","ccpi"]:
    d = pd.read_pickle('../data/raw/%s.pkl' % f)
    print(f, type(d), getattr(d,'index',None).__class__.__name__ if hasattr(d,'index') else '', len(d))
    print(d.tail(3))
