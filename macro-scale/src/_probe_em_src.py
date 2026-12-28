import inspect, akshare as ak, sys
sys.stdout.reconfigure(encoding='utf-8')
print(inspect.getsource(ak.index_global_hist_em)[:1800])
