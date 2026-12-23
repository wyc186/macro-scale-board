import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import numpy as np, pandas as pd
from config import CACHE, RAW
idx = pd.read_pickle(CACHE/"index.pkl")
w = pd.read_pickle(RAW/"width.pkl")
def pctof(x, win=250):
    return x.rolling(win, min_periods=120).apply(lambda s: (s < s.iloc[-1]).mean()*100, raw=False)
r1 = (idx.zz1000/idx.zz1000.shift(20)-1)*100 - (idx.hs300/idx.hs300.shift(20)-1)*100
r2 = (idx.dividend/idx.dividend.shift(20)-1)*100 - (idx.star50/idx.star50.shift(20)-1)*100
p1 = pctof(r1); p2 = pctof(r2)
s1 = pd.Series(np.where(p1>=70, 1, np.where(p1<=30, -1, 0)).astype(float), index=p1.index)
s2 = pd.Series(np.where(p2>=70, -1, np.where(p2<=30, 1, 0)).astype(float), index=p2.index)
net = (w.high20 - w.low20)/5400.0
p3 = pctof(net)
s3 = pd.Series(np.where(p3>=70, 1, np.where(p3<=30, -1, 0)).astype(float), index=p3.index)
df = pd.concat([s1.rename("s1"), s2.rename("s2"), s3.rename("s3")], axis=1)
df = df.reindex(idx.index)
m = df.resample("ME").last()
hs = idx.hs300.dropna().resample("ME").last(); hs.index = hs.index.to_period("M").to_timestamp("M")
zz = idx.zz1000.dropna().resample("ME").last(); zz.index = zz.index.to_period("M").to_timestamp("M")
dv = idx.dividend.dropna().resample("ME").last(); dv.index = dv.index.to_period("M").to_timestamp("M")
st = idx.star50.dropna().resample("ME").last(); st.index = st.index.to_period("M").to_timestamp("M")
m2 = m.copy()
for h in [1, 6, 12]:
    m2["hs_f%d" % h] = (hs.shift(-h)/hs-1)*100
    m2["zz_f%d" % h] = (zz.shift(-h)/zz-1)*100
    m2["dv_f%d" % h] = (dv.shift(-h)/dv-1)*100
    m2["st_f%d" % h] = (st.shift(-h)/st-1)*100
m2["T4_2"] = 0.40*m2.s1 + 0.35*m2.s2          # 只有两个分项（旧口径，宽度缺失）
m2["T4"] = (0.40*m2.s1.fillna(0) + 0.35*m2.s2.fillna(0) + 0.25*m2.s3.fillna(0))
print("样本 %d 月 %s ~ %s" % (len(m2), m2.index[0].date(), m2.index[-1].date()))
print("各分项有效月数: s1 %d  s2 %d  s3 %d" % (m2.s1.notna().sum(), m2.s2.notna().sum(), m2.s3.notna().sum()))
print()
print("T4（三项；宽度缺失时按 0 计）与未来收益 Spearman IC：")
print("%-8s %8s %8s %8s" % ("标的", "1M", "6M", "12M"))
for lab, col in [("沪深300","hs"),("中证1000","zz"),("红利","dv"),("科创50","st")]:
    row = []
    for h in [1,6,12]:
        d = m2[["T4","%s_f%d" % (col,h)]].dropna()
        row.append(d.corr(method="spearman").iloc[0,1] if len(d)>10 else float("nan"))
    print("%-8s %+8.2f %+8.2f %+8.2f" % (lab, row[0], row[1], row[2]))
print()
print("用 2 分项版本（旧口径）的 12M IC（沪深300 / 中证1000 / 红利 / 科创50）：")
for col in ["hs","zz","dv","st"]:
    d = m2[["T4_2","%s_f12" % col]].dropna()
    print("  %-8s %+0.2f (n=%d)" % (col, d.corr(method="spearman").iloc[0,1], len(d)))
print()
print("各分项 12M IC（沪深300 / 中证1000）：")
for c in ["s1","s2","s3"]:
    r = []
    for col in ["hs","zz"]:
        d = m2[[c,"%s_f12" % col]].dropna()
        r.append(d.corr(method="spearman").iloc[0,1] if len(d)>5 else float("nan"))
    print("  %-4s %+0.2f / %+0.2f" % (c, r[0], r[1]))