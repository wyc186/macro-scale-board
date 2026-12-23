import sys, pandas as pd
sys.stdout.reconfigure(encoding='utf-8')
for f in ['drill_forecasts.csv','monthly_forecasts.csv']:
    d = pd.read_csv('../outputs/' + f)
    print('==', f, d.shape, list(d.columns))
    print(d.tail(4).to_string())
