# -*- coding: utf-8 -*-
"""v2 打分内核：连续打分 + 符号自动校准（扩张窗口）。

规则（用户 2026-12-11 定）：
  1. 子信号连续打分 s = tanh(z/2)，z 用稳健标准化（MAD）
  2. 符号由数据定：扩张窗口内 corr(子信号, 下期收益)
     · |corr| <= 0.10  -> 沿用旧符号（静音，不翻）
     · |corr| > 0.10 且持续 6 个月 -> 翻转
  3. 权重 ∝ |corr|，弱信号自动降权
  4. 每次翻转记录到 sign_flips.csv
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import akshare as ak

OUT = Path(__file__).resolve().parents[1] / "outputs"
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def robust_z(x, min_n=24):
    med = x.expanding(min_n).median()
    mad = (x - med).abs().expanding(min_n).median() * 1.4826
    z = (x - med) / mad.replace(0, np.nan)
    return z.clip(-4, 4)


def load_t1():
    p = RAW / "bonds_wide.pkl"
    if not p.exists():
        d = ak.bond_zh_us_rate(start_date="20050101")
        d["日期"] = pd.to_datetime(d["日期"])
        d = d.set_index("日期").sort_index()
        w = pd.DataFrame({
            "cn10": d["中国国债收益率10年"], "cn2": d["中国国债收益率2年"],
            "us10": d["美国国债收益率10年"], "us2": d["美国国债收益率2年"]})
        w.to_pickle(p)
    w = pd.read_pickle(p)
    dxy = pd.read_pickle(Path(__file__).resolve().parents[1] / "data" / "cache" / "dxy.pkl")["dxy"]
    cpi = pd.read_pickle(RAW / "cpi_yoy.pkl")
    me = w.resample("ME").last()
    out = pd.DataFrame({
        "cn10": me.cn10,
        "real": me.cn10 - cpi.resample("ME").last().reindex(me.index, method="ffill"),
        "us2": me.us2,
        "curve": me.us10 - me.us2,
        "spread": me.us10 - me.cn10,
        "dxy": dxy.resample("ME").last().reindex(me.index, method="ffill"),
    })
    return out


def hs300_next():
    h = ak.stock_zh_index_daily(symbol="sh000300")
    h["date"] = pd.to_datetime(h["date"])
    px = h.set_index("date")["close"].astype(float).sort_index()
    r = px.resample("ME").last().pct_change().shift(-1) * 100
    r.index = r.index.to_period("M").to_timestamp("M")
    return r


def main():
    X = load_t1()
    y = hs300_next()
    d = X.join(y.rename("ret"), how="inner").dropna()
    if len(d) < 60:
        print("样本不足")
        return
    print("样本 %d 个月：%s -> %s" % (len(d), d.index[0].date(), d.index[-1].date()))

    cols = list(X.columns)
    # 连续打分（水平越低越"宽松"，方向由符号校准决定，这里先给原始 z）
    S = pd.DataFrame({c: np.tanh(robust_z(d[c]) / 2) for c in cols}, index=d.index)

    signs = {c: 1 for c in cols}
    flip_log = []
    pending = {c: 0 for c in cols}
    comps, names = [], []
    for i in range(len(d)):
        t = d.index[i]
        if i < 36:
            comps.append(np.nan); names.append(t); continue
        hist = d.iloc[:i]
        wsum, acc = 0.0, 0.0
        for c in cols:
            s_hist = S[c].iloc[:i]
            m = pd.concat([s_hist, hist.ret], axis=1).dropna()
            if len(m) < 36:
                continue
            corr = m.iloc[:, 0].corr(m.iloc[:, 1], method="spearman")
            if abs(corr) > 0.10:
                want = int(np.sign(corr))
                if want != signs[c]:
                    pending[c] += 1
                    if pending[c] >= 6:
                        flip_log.append({"date": str(t.date()), "signal": c,
                                         "from": signs[c], "to": want,
                                         "corr": round(float(corr), 3)})
                        signs[c] = want
                        pending[c] = 0
                else:
                    pending[c] = 0
            else:
                pending[c] = 0
            if abs(corr) >= 0.05:
                acc += S[c].iloc[i] * signs[c] * abs(corr)
                wsum += abs(corr)
        comps.append(acc / wsum if wsum else np.nan)
        names.append(t)

    comp = pd.Series(comps, index=names, name="T1_v2")
    res = pd.concat([comp, d.ret], axis=1).dropna()
    ic_v2 = res.T1_v2.corr(res.ret, method="spearman")
    strong = res[res.T1_v2.abs() > 0.2]
    hit = (np.sign(strong.T1_v2) == np.sign(strong.ret)).mean() * 100 if len(strong) else float("nan")
    print("v2 样本外（前36月为训练）：n=%d" % len(res))
    print("  IC = %+.3f" % ic_v2)
    print("  |T|>0.2 的月份 %d 个，方向命中 %.1f%%" % (len(strong), hit))
    print("  |T| 分布：中位 %.2f  均值 %.2f  最大 %.2f" % (res.T1_v2.abs().median(), res.T1_v2.abs().mean(), res.T1_v2.abs().max()))
    # v1 对照：固定符号（cn10 +, real +, us2 -, curve +, spread -, dxy -）
    fixed = {"cn10": 1, "real": 1, "us2": -1, "curve": 1, "spread": -1, "dxy": -1}
    v1 = sum(S[c].iloc[36:] * fixed[c] for c in cols if c in fixed) / len(fixed)
    r1 = pd.concat([v1.rename("T1_v1"), d.ret], axis=1).dropna()
    print("  v1 固定符号同区间 IC = %+.3f（n=%d）" % (r1.T1_v1.corr(r1.ret, method="spearman"), len(r1)))
    print()
    print("符号翻转记录（%d 次）：" % len(flip_log))
    for f in flip_log[-12:]:
        print("  %s  %-7s  %+d -> %+d   corr=%+.3f" % (f["date"], f["signal"], f["from"], f["to"], f["corr"]))
    pd.DataFrame(flip_log).to_csv(OUT / "sign_flips.csv", index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()