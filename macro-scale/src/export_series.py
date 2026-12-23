# -*- coding: utf-8 -*-
"""导出各天平的月度/日度序列，供交互看板使用。"""
import sys, json
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
from pathlib import Path
import numpy as np, pandas as pd, akshare as ak
from config import CACHE, RAW

OUT = Path(__file__).resolve().parents[1] / "outputs" / "kp"
OUT.mkdir(parents=True, exist_ok=True)


def pack(s):
    s = s.dropna()
    return [[d.strftime("%Y-%m-%d"), round(float(v), 4)] for d, v in s.items()]


def hs(sym="sh000300"):
    h = ak.stock_zh_index_daily(symbol=sym)
    h["date"] = pd.to_datetime(h["date"])
    return h.set_index("date")["close"].astype(float).sort_index()


def main():
    out = {}
    b = pd.read_pickle(RAW / "bonds_wide.pkl")
    cpi = pd.read_pickle(RAW / "cpi_yoy.pkl")
    me = b.resample("ME").last()
    real = me.cn10 - cpi.resample("ME").last().reindex(me.index, method="ffill")
    out["T1"] = {"unit": "%", "series": [
        {"name": "名义 10Y", "color": "#1f4e5f", "data": pack(me.cn10)},
        {"name": "实际利率", "color": "#c2410c", "data": pack(real)}]}

    m = pd.read_pickle(CACHE / "margin.pkl")
    bal = m["margin_bal"].dropna().resample("ME").last()
    pct = bal.rolling(60, min_periods=24).apply(lambda s: (s < s.iloc[-1]).mean() * 100)
    out["T3"] = {"unit": "", "series": [
        {"name": "融资余额（万亿）", "color": "#1f4e5f", "data": pack(bal / 1e4)},
        {"name": "水平分位（%）", "color": "#2b6cb0", "data": pack(pct), "axis": "right"}]}

    idx = pd.read_pickle(Path("../data/raw/ccpi.pkl")).resample("ME").last()
    out["T5"] = {"unit": "", "series": [
        {"name": "商品价格指数", "color": "#1f4e5f", "data": pack(idx)}]}

    a, c, e = hs("sh000300"), hs("sh000905"), hs("sz399006")
    d = pd.DataFrame({"hs300": a, "zz500": c, "cyb": e}).dropna()
    d = d[d.index >= "2021-01-01"]
    n = d / d.iloc[0] * 100
    fl = pd.read_pickle(CACHE / "etf_flow.pkl")
    flow = fl["flow_norm"].dropna().resample("ME").last()
    out["T4"] = {"unit": "%", "series": [
        {"name": "ETF 5日净流入/市值", "color": "#1f4e5f", "data": pack(flow)}]}

    from gxl import get_gxl
    _s, _asof, _cached = get_gxl()
    if _s is None:
        print("[WARN] 股息率不可用，T2 序列沿用旧文件")
        _s = None
    if _s is not None:
        cn10 = pd.read_pickle(RAW / "bonds_long.pkl")["cn10"]
        sp = (_s.resample("ME").last() - cn10.resample("ME").last()).dropna()
        out["T2"] = {"unit": "%", "series": [
            {"name": "股息利差", "color": "#1f4e5f", "data": pack(sp)}]}

    # T6：每个合约取「结算前 9 小时」的 p，跨合约可比
    t6 = []
    for asset, color in [("SPX", "#2b6cb0"), ("GOLD", "#d4a017"), ("BTC", "#2f7d4f")]:
        try:
            ev = pd.read_pickle(RAW / "polymarket" / (asset + "_events.pkl"))
            h = pd.read_pickle(RAW / "polymarket" / (asset + "_history.pkl"))
            pts = {}
            for _, r in ev.iterrows():
                tok = r.get("tok_up")
                hv = h.get(tok)
                if not hv or len(hv) < 10:
                    continue
                end = pd.Timestamp(r["end"])
                end = end.tz_localize("UTC") if end.tzinfo is None else end.tz_convert("UTC")
                tgt = end - pd.Timedelta(hours=9)
                s = pd.Series([x["p"] for x in hv],
                              index=pd.to_datetime([x["t"] for x in hv], unit="s", utc=True)).sort_index()
                i = s.index.get_indexer([tgt], method="nearest")[0]
                if i < 0 or abs((s.index[i] - tgt).total_seconds()) > 3 * 3600:
                    continue
                pts[end] = float(s.iloc[i])
            if len(pts) < 10:
                continue
            s = pd.Series(pts).sort_index()
            s = s[s.index >= s.index.max() - pd.Timedelta(days=365)]
            s = s.rolling(7, min_periods=3).mean().dropna()
            t6.append({"name": asset + "（7日均）", "color": color, "data": pack(s)})
        except Exception as ex:
            print("skip", asset, str(ex)[:60])
    if t6:
        out["T6"] = {"unit": "p", "series": t6}

    p = OUT / "series.json"
    p.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    for k, v in out.items():
        print(k, [len(s["data"]) for s in v["series"]])
    print("bytes", p.stat().st_size)


if __name__ == "__main__":
    main()