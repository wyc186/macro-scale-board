import akshare as ak, pandas as pd
def t(n,f):
    try:
        d=f(); print(f"OK {n}: {d.shape if hasattr(d,'shape') else ''} {str(d.columns.tolist())[:90] if hasattr(d,'columns') else ''}")
        print("   tail:", str(d.tail(1).values)[:160])
    except Exception as e: print(f"FAIL {n}: {str(e)[:90]}")
t("futures_global_hist_em 黄金", lambda: ak.futures_global_hist_em(symbol="COMEX黄金"))
t("index_global_hist_em 黄金", lambda: ak.index_global_hist_em(symbol="黄金"))
print("crypto fns:", [x for x in dir(ak) if "crypto" in x.lower()][:12])
t("index_us_stock_sina .NDX", lambda: ak.index_us_stock_sina(symbol=".NDX"))
