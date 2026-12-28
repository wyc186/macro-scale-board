import sys
sys.stdout.reconfigure(encoding="utf-8")
import traceback
try:
    import akshare as ak
    for name, fn in [("dxy", lambda: ak.index_global_hist_em(symbol="美元指数")),
                     ("ccpi", lambda: ak.macro_china_commodity_price_index()),
                     ("usinx", lambda: ak.index_us_stock_sina(symbol=".INX"))]:
        try:
            d = fn(); print(name, "OK", d.shape); print(d.tail(2).to_string()[:500])
        except Exception as e:
            print(name, "ERR", repr(e)[:300])
except Exception as e:
    print("import err", e)
