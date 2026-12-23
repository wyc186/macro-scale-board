import akshare as ak, pandas as pd
def t(name, fn):
    try:
        d=fn()
        if isinstance(d,pd.DataFrame):
            print(f"OK {name}: {d.shape} cols={list(d.columns)[:8]}")
            print("   tail:", str(d.tail(2).values)[:260])
        else: print("OK",name,str(d)[:120])
    except Exception as e:
        print(f"FAIL {name}: {type(e).__name__} {str(e)[:100]}")
t("index_us_stock_sina .INX", lambda: ak.index_us_stock_sina(symbol=".INX"))
t("index_us_stock_sina .DJI", lambda: ak.index_us_stock_sina(symbol=".DJI"))
t("sh000001", lambda: ak.stock_zh_index_daily(symbol="sh000001"))
t("index_global_hist_em 标普500", lambda: ak.index_global_hist_em(symbol="标普500"))
t("index_global_hist_em 纳斯达克", lambda: ak.index_global_hist_em(symbol="纳斯达克"))
