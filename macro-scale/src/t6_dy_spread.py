import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd, akshare as ak
from pathlib import Path
from config import RAW

dy = ak.stock_a_gxl_lg()
dy["日期"] = pd.to_datetime(dy["日期"])
dy = dy.set_index("日期")["股息率"].astype(float).sort_index()
b = pd.read_pickle(RAW / "bonds_long.pkl")
cn10 = b["cn10"]
pe = pd.read_pickle(RAW / ".." / "cache" / "pe300.pkl") if False else None
pe_d = ak.stock_index_pe_lg(symbol="沪深300")
pe_d["日期"] = pd.to_datetime(pe_d["日期"])
pe_s = pe_d.set_index("日期")["滚动市盈率"].astype(float).sort_index()

h = ak.stock_zh_index_daily(symbol="sh000300")
h["date"] = pd.to_datetime(h["date"])
px = h.set_index("date")["close"].astype(float).sort_index()
ret = px.resample("ME").last().pct_change().shift(-1) * 100
ret.index = ret.index.to_period("M").to_timestamp("M")

tn = cn10.resample("ME").last()
dy_m = dy.resample("ME").last().reindex(tn.index, method="ffill")
pe_m = pe_s.resample("ME").last().reindex(tn.index, method="ffill")
erp = 100 / pe_m - tn
spread = dy_m - tn
dev = spread - spread.rolling(60, min_periods=24).median()

d = pd.DataFrame({"dy": dy_m, "tn": tn, "erp": erp, "spread": spread, "dev": dev, "ret": ret}).dropna()
print("样本 %d 个月：%s -> %s" % (len(d), d.index[0].date(), d.index[-1].date()))
print("当前：股息率 %.2f%%  10Y %.2f%%  利差 %.2f%%  ERP %.2f%%" % (d.dy.iloc[-1], d.tn.iloc[-1], d.spread.iloc[-1], d.erp.iloc[-1]))
print()
for nm in ["erp", "spread", "dy", "dev"]:
    c = d[nm].corr(d.ret, method="spearman")
    print("  %-8s vs 下月收益: Spearman IC = %+.3f" % (nm, c))
print()
print("== 分时段（符号是否稳定）==")
for lo, hi, lab in [("2005", "2014", "2005-2014"), ("2015", "2020", "2015-2020"), ("2021", "2026", "2021-2026")]:
    s = d[(d.index >= lo) & (d.index <= hi + "-12")]
    if len(s) < 24:
        continue
    print("  %s (n=%d): ERP %+.3f  股息利差 %+.3f  偏离 %+.3f" % (
        lab, len(s), s.erp.corr(s.ret, method="spearman"),
        s.spread.corr(s.ret, method="spearman"), s.dev.corr(s.ret, method="spearman")))
print()
print("== 股息利差分档 ==")
d["q"] = pd.qcut(d.spread, 5, labels=["最低", "2", "3", "4", "最高"])
t = d.groupby("q", observed=True).agg(n=("ret", "size"), 下月均值=("ret", lambda s: round(s.mean(), 2)),
                                     胜率=("ret", lambda s: round((s > 0).mean() * 100, 0)))
print(t.to_string())