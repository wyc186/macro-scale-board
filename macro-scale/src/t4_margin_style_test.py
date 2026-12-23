import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd
from config import CACHE
idx = pd.read_pickle(CACHE / "index.pkl")
d = pd.read_pickle("../data/raw/margin_detail.pkl")
d["date"] = pd.to_datetime(d.date.astype(str))
d = d.set_index("date").sort_index()
d["total"] = d.tech + d.main + d.other
d["tech_share"] = d.tech / d.total
px = {"hs": idx.hs300, "cyb": idx.star50, "div": idx.dividend, "zz1000": idx.zz1000}
def fwd(s, t, days):
    a = s.asof(t); b = s.asof(t + pd.Timedelta(days=days))
    return (b/a - 1) * 100 if (a == a and b == b) else np.nan
for h in [30, 60, 90, 180]:
    for k, s in px.items():
        d["%s_%dd" % (k, h)] = [fwd(s, t, h) for t in d.index]
print("样本 %d 期 %s ~ %s" % (len(d), d.index[0].date(), d.index[-1].date()))
print()
print("科技融资占比 vs 未来收益（Spearman）:")
print("%8s %10s %10s %10s" % ("期限", "沪深300", "科创50", "红利ETF"))
for h in [30, 60, 90, 180]:
    r = []
    for k in ["hs", "cyb", "div"]:
        x = d[["tech_share", "%s_%dd" % (k, h)]].dropna()
        r.append(x.corr(method="spearman").iloc[0,1] if len(x) > 5 else np.nan)
    print("%6d 日 %+10.2f %+10.2f %+10.2f" % (h, r[0], r[1], r[2]))
print()
print("分档（tech_share 中位）：")
for h in [60, 180]:
    x = d[["tech_share", "hs_%dd" % h, "cyb_%dd" % h, "div_%dd" % h]].dropna()
    x["g"] = np.where(x.tech_share > x.tech_share.median(), "高", "低")
    for g, grp in x.groupby("g"):
        print("  %d日 %s: 沪深%+.1f%% 科创%+.1f%% 红利%+.1f%% (n=%d)" % (h, g,
              grp["hs_%dd" % h].mean(), grp["cyb_%dd" % h].mean(), grp["div_%dd" % h].mean(), len(grp)))
print()
print("当前 tech_share = %.3f，历史分位 %.0f%%" % (d.tech_share.iloc[-1],
      (d.tech_share < d.tech_share.iloc[-1]).mean()*100))