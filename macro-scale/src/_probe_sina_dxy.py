import inspect, akshare as ak, sys
sys.stdout.reconfigure(encoding='utf-8')
print(inspect.signature(ak.index_global_hist_sina))
print((inspect.getdoc(ak.index_global_hist_sina) or '')[:800])
print(inspect.getsource(ak.index_global_hist_sina)[:800])
