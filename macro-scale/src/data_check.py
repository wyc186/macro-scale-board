# -*- coding: utf-8 -*-
"""每日数据自检 v2（2026-12-18）：用「交易日滞后」而不是宽松的天数。

- 参考日：A股 = 最近一个已收盘的交易日；美股 = 上一个工作日（北京次日 05:00 收盘）。
- 每个源有「可接受滞后」exp_lag（交易日），超过 → LAG（差 1 天）/ STALE（≥2 天）。
- 同时读 outputs/kp/fetch_status.json（fetch.py 写入）：抓取失败的直接列 FAILED。
输出：outputs/kp/data_check.json
"""
import sys, json
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
from pathlib import Path
import pandas as pd

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
RAW = ROOT / "data" / "raw"
CACHE = ROOT / "data" / "cache"
OUT = ROOT / "outputs"
KP = OUT / "kp"
HL = ROOT.parents[1] / "hyperliquid"
NOW = pd.Timestamp.now()
TODAY = NOW.normalize()


def prev_wd(d):
    d = d - pd.Timedelta(days=1)
    while d.weekday() >= 5:
        d -= pd.Timedelta(days=1)
    return d


A_REF = TODAY if (TODAY.weekday() < 5 and NOW.hour >= 16) else prev_wd(TODAY)
# NYSE 全天休市日（2025–2027）——US_REF 要按交易日，不能简单用「上一个工作日」
US_HOLIDAYS = {
    "2025-01-01","2025-01-20","2025-02-17","2025-04-18","2025-05-26","2025-06-19","2025-07-04","2025-09-01","2025-11-27","2025-12-25",
    "2026-01-01","2026-01-19","2026-02-16","2026-04-03","2026-05-25","2026-06-19","2026-07-03","2026-09-07","2026-11-26","2026-12-25",
    "2027-01-01","2027-01-18","2027-02-15","2027-03-26","2027-05-31","2027-06-18","2027-07-05","2027-09-06","2027-11-25","2027-12-24",
}
def prev_us_td(d):
    d = d - pd.Timedelta(days=1)
    while d.weekday() >= 5 or d.strftime("%Y-%m-%d") in US_HOLIDAYS:
        d -= pd.Timedelta(days=1)
    return d
US_REF = prev_us_td(TODAY)

# name, path, freq, 参考(A/US), 可接受滞后(交易日), 用途, 是否停用
SPECS = [
    ("A股指数", CACHE / "index.pkl", "每交易日", "A", 0, "T1 / T3 / T5 / drill", False),
    ("债券收益率", CACHE / "bonds.pkl", "每交易日", "A", 0, "T1", False),
    ("美元指数", CACHE / "dxy.pkl", "每交易日", "US", 0, "T1", False),
    ("两融", CACHE / "margin.pkl", "每交易日", "A", 0, "T3", False),
    ("商品期货", CACHE / "futures.pkl", "每交易日", "A", 0, "T5 / 交易层", False),
    ("估值PE", CACHE / "pe300.pkl", "每交易日", "A", 1, "T2", False),
    ("市净率", CACHE / "all_pb.pkl", "每交易日", "A", 1, "T2", False),
    ("ETF 份额/净流入", CACHE / "etf_flow.pkl", "每交易日", "A", 1, "T4", False),
    ("涨跌宽度", RAW / "width.pkl", "每交易日", "A", 1, "T3", False),
    ("股息率", RAW / "gxl.pkl", "每交易日", "A", 1, "T2", False),
    ("标普500(US_INX)", RAW / "index" / "US_INX.pkl", "每交易日", "US", 0, "T6 / drill", False),
    ("KP 商品情绪", RAW / "kp_sent" / "panel.pkl", "每交易日", "A", 0, "T5", False),
    ("基金新发", CACHE / "newfund.pkl", "每月", "M", 0, "T4", False),
    ("CPI同比", RAW / "cpi_yoy.pkl", "每月", "M", 0, "T1 实际利率", False),
    ("PPI同比", RAW / "ppi_yoy.pkl", "每月", "M", 0, "参考", False),
    ("南华/商品价格指数", RAW / "ccpi.pkl", "每周", "A", 9, "旧图（T5 已换 KP）", False),
    ("巴西/贸易差额", RAW / "trade_balance.pkl", "每月", "M", 0, "已停用", True),
    ("美国消费", RAW / "us_cons.pkl", "每月", "M", 0, "已停用", True),
]
# 实盘/预测类（用交易日）
CSV_SPECS = [
    ("盘口记录", HL / "signals_history.csv", "A", 0, "T6 交易"),
    ("T6 对账", HL / "outcomes.csv", "A", 0, "T6"),
    ("日度预测", OUT / "drill_forecasts.csv", "A", 0, "drill"),
    ("日度记分", OUT / "drill_scores.csv", "A", 1, "drill"),
]
MONTH_DAYS = {"基金新发": 40, "CPI同比": 60, "PPI同比": 60, "巴西/贸易差额": 45, "美国消费": 45}


def last_date(p):
    try:
        d = pd.read_pickle(p)
        if isinstance(d, pd.DataFrame) and "date" in d.columns:
            return pd.to_datetime(d["date"]).max()
        return pd.to_datetime(d.index).max()
    except Exception:
        return None


def wd_lag(last, ref):
    """last 到 ref 之间的工作日数（不含 last，含 ref）。"""
    if last is None:
        return None
    last = pd.Timestamp(last).normalize()
    n, d = 0, last
    while d < ref:
        d += pd.Timedelta(days=1)
        if d.weekday() < 5:
            n += 1
    return n


def main():
    items = []
    for name, p, freq, ref, exp, used, dep in SPECS:
        if not Path(p).exists():
            items.append({"name": name, "last": None, "age": None, "freq": freq, "used_by": used,
                          "status": "N/A" if dep else "MISSING", "lag": None, "exp": exp})
            continue
        d = last_date(p)
        if d is None:
            items.append({"name": name, "last": None, "age": None, "freq": freq, "used_by": used,
                          "status": "N/A" if dep else "MISSING", "lag": None, "exp": exp})
            continue
        if dep:
            st = "N/A"
            lag = None
        elif ref == "M":
            age = int((TODAY - d.normalize()).days)
            lim = MONTH_DAYS.get(name, 45)
            st = "OK" if age <= lim else "STALE"
            lag = None
        else:
            r = A_REF if ref == "A" else US_REF
            lag = wd_lag(d, r)
            st = "OK" if lag <= exp else ("LAG" if lag == exp + 1 else "STALE")
        items.append({"name": name, "last": d.strftime("%Y-%m-%d"),
                      "age": int((TODAY - d.normalize()).days), "freq": freq, "used_by": used,
                      "status": st, "lag": lag, "exp": exp})
    for name, p, ref, exp, used in CSV_SPECS:
        try:
            d = pd.read_csv(p)
            dd = pd.to_datetime(str(d.iloc[-1, 0])[:10])
            r = A_REF if ref == "A" else US_REF
            lag = wd_lag(dd, r)
            st = "OK" if lag <= exp else ("LAG" if lag == exp + 1 else "STALE")
            items.append({"name": name, "last": dd.strftime("%Y-%m-%d"),
                          "age": int((TODAY - dd.normalize()).days), "freq": "每交易日", "used_by": used,
                          "status": st, "lag": lag, "exp": exp})
        except Exception:
            items.append({"name": name, "last": None, "age": None, "freq": "每交易日", "used_by": used,
                          "status": "MISSING", "lag": None, "exp": exp})
    try:
        ck = Path(__file__).resolve().parents[2] / "kp_site" / "session.json"
        age = int((TODAY - pd.Timestamp(ck.stat().st_mtime, unit="s").normalize()).days)
        items.append({"name": "KP cookie", "last": pd.Timestamp(ck.stat().st_mtime, unit="s").strftime("%Y-%m-%d"),
                      "age": age, "freq": "登录时刷新", "used_by": "T5 抓取",
                      "status": "OK" if age <= 30 else "STALE", "lag": None, "exp": 30})
    except Exception:
        pass
    # 抓取失败（fetch.py 写入）
    try:
        fs = json.loads((KP / "fetch_status.json").read_text(encoding="utf-8"))
        for src in fs.get("failed", []):
            items.append({"name": "fetch失败:" + src, "last": fs.get("date"), "age": 0, "freq": "每交易日",
                          "used_by": "本次抓取", "status": "FAILED", "lag": None, "exp": 0})
    except Exception:
        pass
    n_bad = sum(1 for i in items if i["status"] in ("STALE", "MISSING", "LAG", "FAILED"))
    out = {"as_of": TODAY.strftime("%Y-%m-%d"), "a_ref": str(A_REF.date()), "us_ref": str(US_REF.date()),
           "items": items, "n_stale": n_bad,
           "n_stale_strict": sum(1 for i in items if i["status"] in ("STALE", "MISSING", "FAILED"))}
    (KP / "data_check.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    for it in items:
        tail = (" lag=%s(允许%s)" % (it.get("lag"), it.get("exp"))) if it.get("lag") is not None else ""
        print("%-8s %-20s %s%s" % (it["status"], it["name"], it["last"], tail))
    print("数据自检：%d 项，异常 %d 项（其中严 %d）" % (len(items), n_bad, out["n_stale_strict"]))


if __name__ == "__main__":
    main()
