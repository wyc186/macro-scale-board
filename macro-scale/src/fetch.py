# -*- coding: utf-8 -*-
"""Day2-Day3：六架天平的取数层。全部带.pkl 缓存，可重复跑。

用法：
    python fetch.py bonds dxy margin futures index pe etf
    python fetch.py all
"""
import sys
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date

import akshare as ak
import pandas as pd
import requests

from config import (RAW, CACHE, COMMODITY_POOL, IDX, STYLE_ETFS, ETF_POOL_N)
from util import read_cache, write_cache, with_retry

START = "20180101"


# ---------------- T1 利率与美元 ----------------
def fetch_bonds():
    df = with_retry(lambda: ak.bond_zh_us_rate(start_date=START))
    df["日期"] = pd.to_datetime(df["日期"])
    df = df.set_index("日期").sort_index()
    out = pd.DataFrame({
        "cn2": df["中国国债收益率2年"],
        "cn10": df["中国国债收益率10年"],
        "us2": df["美国国债收益率2年"],
        "us10": df["美国国债收益率10年"],
        "us30": df["美国国债收益率30年"],
    })
    out["spread_10y"] = out["us10"] - out["cn10"]
    out["us_2s10s"] = out["us10"] - out["us2"]
    out["cn_10_2"] = out["cn10"] - out["cn2"]
    write_cache("bonds", out)
    # 长历史版（2005 起）也要每天更新，否则 T2/T1 里的"实际利率、利差"会停在旧日期。
    # bonds_long.pkl 只存 cn10 / us10 / us2 / cn2 四列。
    out_long = out[["cn2", "cn10", "us2", "us10"]].copy()
    out_long.index.name = "日期"
    # 不能直接覆盖：fetch_bonds 从 START(2018) 起，覆盖会把 2005-2017 的历史抹掉。
    # 与已有长历史合并（新的覆盖旧的）。
    lp = RAW / "bonds_long.pkl"
    if lp.exists():
        old = pd.read_pickle(lp)
        merged = pd.concat([old, out_long])
        merged = merged[~merged.index.duplicated(keep="last")].sort_index()
        out_long = merged
    out_long.to_pickle(lp)
    return out


def fetch_dxy_http():
    """东财 push2his 的 https 经常连不上；同一接口走 http 可以通（2026-12-28 实测）。"""
    url = "http://push2his.eastmoney.com/api/qt/stock/kline/get"
    params = {"secid": "100.UDI", "klt": "101", "fqt": "1", "lmt": "50000",
              "end": "20500000", "iscca": "1",
              "fields1": "f1,f2,f3,f4,f5,f6,f7,f8",
              "fields2": "f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61,f62,f63,f64",
              "ut": "f057cbcbce2a86e2866ab8877db1d059", "forcect": "1"}
    j = None
    for i in range(10):
        try:
            r = requests.get(url, params=params, timeout=30)
            if r.status_code == 200 and r.text.strip().startswith("{"):
                j = r.json()
                break
        except Exception:
            pass
        time.sleep(4)
    if j is None:
        raise RuntimeError("dxy http fallback failed after 10 tries")
    df = pd.DataFrame([x.split(",") for x in j["data"]["klines"]])
    df["日期"] = pd.to_datetime(df[0])
    s = pd.Series(pd.to_numeric(df[2]).values, index=df["日期"]).sort_index()
    s = s[~s.index.duplicated(keep="last")]
    write_cache("dxy", s.to_frame("dxy"))
    return s


def fetch_dxy():
    try:
        df = with_retry(lambda: ak.index_global_hist_em(symbol="美元指数"))
        df["日期"] = pd.to_datetime(df["日期"])
        s = df.set_index("日期")["最新价"].astype(float).sort_index()
        s = s[~s.index.duplicated(keep="last")]
        write_cache("dxy", s.to_frame("dxy"))
        return s
    except Exception as e:
        print("[WARN] dxy akshare 失败（%s）→ 改走东财 http" % str(e)[:80], flush=True)
        return fetch_dxy_http()


def fetch_ccpi():
    """南华/商品价格指数（周频）。之前没人每天拉 → 停在 12-10 被 data_check 报警。"""
    df = ak.macro_china_commodity_price_index()
    df["日期"] = pd.to_datetime(df["日期"])
    s = df.set_index("日期")["最新值"].astype(float).sort_index()
    s = s[~s.index.duplicated(keep="last")]
    s.to_pickle(RAW / "ccpi.pkl")
    return s


# ---------------- T3 两融 ----------------
def fetch_margin():
    df = with_retry(lambda: ak.stock_margin_account_info())
    df["日期"] = pd.to_datetime(df["日期"])
    df = df.set_index("日期").sort_index()
    out = pd.DataFrame({
        "margin_bal": df["融资余额"],
        "margin_buy": df["融资买入额"],
        "maint_ratio": df["平均维持担保比例"],
        "short_bal": df["融券余额"],       # 2026-12-15 加入
        "short_sell": df["融券卖出额"],
    })
    write_cache("margin", out)
    return out


# ---------------- T4 市场宽度 ----------------
def fetch_width():
    w = with_retry(lambda: ak.stock_a_high_low_statistics(symbol="all"))
    w["date"] = pd.to_datetime(w["date"])
    w = w.set_index("date").sort_index()
    w.to_pickle(RAW / "width.pkl")
    return w


# ---------------- T5 商品 ----------------
def _one_future(sym):
    df = with_retry(lambda: ak.futures_main_sina(symbol=sym, start_date=START,
                                                  end_date=date.today().strftime("%Y%m%d")))
    df["日期"] = pd.to_datetime(df["日期"])
    s = df.set_index("日期")["收盘价"].astype(float).sort_index()
    s.to_frame("close").to_pickle(RAW / "futures" / f"{sym}.pkl")
    return sym, len(s)


def fetch_futures(force=False):
    """默认只补新品种，但过期(>1天)的也要刷新 —— 否则 pkl 一旦生成就永不更新。"""
    today = pd.Timestamp(date.today())
    todo = []
    for s in COMMODITY_POOL:
        p = RAW / "futures" / f"{s}.pkl"
        if force or not p.exists():
            todo.append(s)
            continue
        try:
            last = pd.Timestamp(pd.read_pickle(p).index[-1])
            if (today - last.normalize()).days > 1:
                todo.append(s)
        except Exception:
            todo.append(s)
    if todo:
        # 同样串行：py_mini_racer 线程不安全
        for s in todo:
            try:
                _one_future(s)
            except Exception as e:
                print("FUT FAIL", s, e)
    panel = {}
    for s in COMMODITY_POOL:
        p = RAW / "futures" / f"{s}.pkl"
        if p.exists():
            panel[s] = pd.read_pickle(p)["close"]
    px = pd.DataFrame(panel).sort_index()
    write_cache("futures", px)
    return px


# ---------------- T4 指数与风格 ETF ----------------
def _one_index(code):
    df = with_retry(lambda: ak.stock_zh_index_daily(symbol=code))
    df["date"] = pd.to_datetime(df["date"])
    s = df.set_index("date")["close"].astype(float).sort_index()
    s = s[s.index >= pd.Timestamp(START)]
    s.to_frame("close").to_pickle(RAW / "index" / f"{code}.pkl")
    return code, len(s)


def _one_etf_px(code, start="20200101"):
    """新浪优先（稳定），东财兜底。"""
    sym = ("sh" if code.startswith(("51", "56", "58")) else "sz") + code
    try:
        df = with_retry(lambda: ak.fund_etf_hist_sina(symbol=sym), tries=2)
        df["date"] = pd.to_datetime(df["date"])
        s = df.set_index("date")["close"].astype(float).sort_index()
    except Exception:
        df = with_retry(lambda: ak.fund_etf_hist_em(symbol=code, period="daily",
                                                    start_date=start,
                                                    end_date=date.today().strftime("%Y%m%d"),
                                                    adjust=""))
        df["日期"] = pd.to_datetime(df["日期"])
        s = df.set_index("日期")["收盘"].astype(float).sort_index()
    s = s[s.index >= pd.Timestamp(start)]
    s.to_frame("close").to_pickle(RAW / "etf_px" / f"{code}.pkl")
    return code, len(s)


def fetch_index():
    codes = list(IDX.values()) + list(STYLE_ETFS.values())
    # 不能用线程池：akshare 的 py_mini_racer 不是线程安全的，会直接段错误（2026-12-15 夜间崩在这）
    for c in codes:
        try:
            if c.startswith(("sh", "sz")):
                _one_index(c)
            else:
                _one_etf_px(c)
        except Exception as e:
            print("IDX FAIL", c, e)
    panel = {}
    for name, c in {**IDX, **STYLE_ETFS}.items():
        sub = "index" if c.startswith(("sh", "sz")) else "etf_px"
        p = RAW / sub / f"{c}.pkl"
        if p.exists():
            panel[name] = pd.read_pickle(p)["close"]
    px = pd.DataFrame(panel).sort_index()
    write_cache("index", px)
    return px


# ---------------- T2 估值 ----------------
def fetch_pe():
    df = with_retry(lambda: ak.stock_index_pe_lg(symbol="沪深300"))
    df["日期"] = pd.to_datetime(df["日期"])
    df = df.set_index("日期").sort_index()
    df["eps"] = df["指数"] / df["滚动市盈率"]
    write_cache("pe300", df[["指数", "滚动市盈率", "eps"]])
    return df


def fetch_all_pb():
    df = with_retry(lambda: ak.stock_a_all_pb())
    df["date"] = pd.to_datetime(df["date"])
    df = df.set_index("date").sort_index()
    write_cache("all_pb", df)
    return df


# ---------------- T4 ETF 份额与净流入 ----------------
def _share_one(d: str):
    p = RAW / "etf_shares" / f"{d}.pkl"
    if p.exists():
        return d, 0
    df = with_retry(lambda: ak.fund_etf_scale_sse(date=d), tries=3, sleep=0.5)
    df["基金代码"] = df["基金代码"].astype(str)
    df[["基金代码", "基金简称", "基金份额"]].to_pickle(p)
    return d, len(df)


def trading_days(start="2021-01-01"):
    idx = pd.read_pickle(RAW / "index" / "sh000300.pkl").index
    return [d.strftime("%Y%m%d") for d in idx if d >= pd.Timestamp(start)]


def fetch_etf_shares(days=None, workers=8):
    days = days or trading_days()
    done, fail = 0, []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(_share_one, d): d for d in days}
        for f in as_completed(futs):
            try:
                f.result(); done += 1
            except Exception as e:
                fail.append((futs[f], str(e)[:60]))
            if (done + len(fail)) % 100 == 0:
                print(f"  shares {done+len(fail)}/{len(days)} fail={len(fail)}", flush=True)
    print(f"shares done={done} fail={len(fail)}", flush=True)
    return fail


def etf_classifier():
    """基金类型表：只用 类型 字段筛股票型。"""
    p = CACHE / "etf_class.pkl"
    if p.exists():
        return pd.read_pickle(p)
    df = with_retry(lambda: ak.fund_etf_fund_daily_em())
    df["基金代码"] = df["基金代码"].astype(str)
    out = df[["基金代码", "基金简称", "类型"]].copy()
    out.to_pickle(p)
    return out


def ensure_etf_pool():
    """按 份额×市价 排序选出沪市股票型 ETF 前 N，写死到 etf_pool.json。"""
    from config import RAW
    jp = RAW / "etf_pool.json"
    if jp.exists():
        return json.loads(jp.read_text(encoding="utf-8"))
    latest = sorted([p.stem for p in (RAW / "etf_shares").glob("*.pkl")])[-1]
    sh = pd.read_pickle(RAW / "etf_shares" / f"{latest}.pkl")
    cls = etf_classifier()
    cls = cls[cls["类型"].astype(str).str.contains("股票")]
    cls = cls[~cls["类型"].astype(str).str.contains("QDII|港股|海外")]
    px = ak.fund_etf_fund_daily_em()
    px["基金代码"] = px["基金代码"].astype(str)
    px = px[["基金代码", "市价"]].copy()
    px["市价"] = pd.to_numeric(px["市价"], errors="coerce")
    m = sh.merge(cls[["基金代码", "类型"]], on="基金代码").merge(px, on="基金代码")
    m = m[m["基金代码"].str.startswith(("51", "56", "58"))]      # 沪市
    m = m[~m["基金代码"].str.startswith(("511", "518", "513", "501"))]
    m["aum"] = m["基金份额"] * m["市价"]
    m = m.dropna(subset=["aum"]).sort_values("aum", ascending=False)
    pool = m.head(ETF_POOL_N)["基金代码"].tolist()
    meta = {"as_of": latest, "codes": pool,
            "names": dict(zip(m["基金代码"], m["基金简称"])),
            "coverage": float(m.head(ETF_POOL_N)["aum"].sum() / m["aum"].sum())}
    jp.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta


def build_etf_flow():
    """flow_t = Σ (份额_t - 份额_t-1) * 收盘_t，按池内 ETF 聚合。"""
    files = sorted((RAW / "etf_shares").glob("*.pkl"))
    if not files:
        raise RuntimeError("no etf_shares cached")
    frames = {}
    for p in files:
        d = pd.to_datetime(p.stem)
        frames[d] = pd.read_pickle(p).set_index("基金代码")["基金份额"]
    shares = pd.DataFrame(frames).T.sort_index()
    meta = ensure_etf_pool()
    pool = [c for c in meta["codes"] if c in shares.columns]

    px = {}
    for c in pool:
        fp = RAW / "etf_px" / f"{c}.pkl"
        if fp.exists():
            px[c] = pd.read_pickle(fp)["close"]
    prices = pd.DataFrame(px).sort_index()

    sh = shares[pool]
    pr = prices.reindex(sh.index).ffill(limit=5)
    chg = sh.diff()
    flow = (chg * pr).sum(axis=1) / 1e8          # 亿元
    aum = (sh * pr).sum(axis=1) / 1e8
    out = pd.DataFrame({"flow_1d": flow, "aum": aum})
    out["flow_5d"] = flow.rolling(5).sum()
    out["flow_norm"] = out["flow_5d"] / out["aum"] * 100   # %
    write_cache("etf_flow", out)
    return out


def fetch_lof_501312():
    """501312 华宝海外科技 LOF：交易所份额数据不含 LOF，只能用场内成交额（vol×close 近似）。"""
    url = ("https://money.finance.sina.com.cn/quotes_service/api/json_v2.php/"
           "CN_MarketData.getKLineData?symbol=sh501312&scale=240&ma=no&datalen=1000")
    r = with_retry(lambda: requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=25))
    d = pd.DataFrame(r.json())
    d["date"] = pd.to_datetime(d["day"])
    d = d.set_index("date").sort_index()
    out = pd.DataFrame({"close": pd.to_numeric(d["close"], errors="coerce"),
                        "volume": pd.to_numeric(d["volume"], errors="coerce")})
    out["amount"] = out["volume"] * out["close"] / 1e8   # 亿元（近似）
    out.to_pickle(RAW / "lof_501312.pkl")
    return out


EXTRA_ETFS = []   # 跨境三只（标普500/纳指/巴西）2026-12-16 已从 T4 移除


def fetch_etf_prices(pool=None):
    """为池内 ETF 拉日线（增量）。"""
    meta = ensure_etf_pool()
    codes = pool or (meta["codes"] + EXTRA_ETFS)
    todo = []
    for c in codes:
        p = RAW / "etf_px" / f"{c}.pkl"
        if not p.exists():
            todo.append(c)
        else:
            last = pd.read_pickle(p).index.max()
            if last < pd.Timestamp(date.today()) - pd.Timedelta(days=3):
                todo.append(c)
    # 串行：新浪接口在多线程下会触发底层崩溃
    ok = 0
    for c in todo:
        try:
            _one_etf_px(c)
            ok += 1
        except Exception as e:
            print("ETF PX FAIL", c, str(e)[:60])
        time.sleep(0.2)
    print(f"etf px ok={ok}/{len(todo)}", flush=True)
    return len(todo)


def fetch_macro():
    """CPI / PPI 同比（月频）。akshare 的 macro_china_cpi_yearly/ppi_yearly 源只到 2025-08；
    改用东财 datacenter API（同一口径：全国同比），最新到 2026-11。"""
    H = {"User-Agent": "Mozilla/5.0", "Referer": "https://data.eastmoney.com/"}

    def em(report, col):
        out = {}
        page = 1
        while page <= 10:
            r = requests.get("https://datacenter-web.eastmoney.com/api/data/v1/get",
                             params={"reportName": report, "columns": "ALL", "pageNumber": page,
                                     "pageSize": 500, "sortColumns": "REPORT_DATE", "sortTypes": -1},
                             headers=H, timeout=30)
            j = r.json()
            data = (j.get("result") or {}).get("data") or []
            if not data:
                break
            for d in data:
                if d.get("REPORT_DATE") and d.get(col) is not None:
                    out[pd.Timestamp(d["REPORT_DATE"])] = float(d[col])
            if len(data) < 500:
                break
            page += 1
        return pd.Series(out).sort_index()

    cpi = em("RPT_ECONOMY_CPI", "NATIONAL_SAME")
    ppi = em("RPT_ECONOMY_PPI", "BASE_SAME")
    if len(cpi) < 100 or len(ppi) < 100:
        raise RuntimeError("eastmoney 返回过短: cpi=%d ppi=%d" % (len(cpi), len(ppi)))
    cpi.to_pickle(RAW / "cpi_yoy.pkl")
    ppi.to_pickle(RAW / "ppi_yoy.pkl")
    return cpi, ppi


FAILED = []


def _run(c):
    if c == "bonds": print(fetch_bonds().tail(2))
    elif c == "dxy": print(fetch_dxy().tail(2))
    elif c == "ccpi": print(fetch_ccpi().tail(2))
    elif c == "margin": print(fetch_margin().tail(2))
    elif c == "futures": print(fetch_futures().tail(2).iloc[:, :3])
    elif c == "index": print(fetch_index().tail(2).iloc[:, :3])
    elif c == "pe": print(fetch_pe().tail(2))
    elif c == "width": print(fetch_width().tail(2))
    elif c == "pb": print(fetch_all_pb().tail(2))
    elif c == "macro":
        cpi, ppi = fetch_macro()
        print("cpi", len(cpi), cpi.index[-1].date(), cpi.iloc[-1], "| ppi", len(ppi), ppi.index[-1].date(), ppi.iloc[-1])
    elif c == "etf":
        # 份额 / 成分 / 流向 与 价格 分开，价格失败不该毁掉流向
        for step in (fetch_etf_shares, fetch_etf_prices, ensure_etf_pool, build_etf_flow, fetch_lof_501312):
            try:
                r = step()
                if r is not None:
                    print(r.tail(3) if hasattr(r, "tail") else r)
            except Exception as e:
                print("[WARN] etf/%s 失败: %s" % (step.__name__, str(e)[:80]), flush=True)
                FAILED.append("etf:" + step.__name__)


if __name__ == "__main__":
    cmds = sys.argv[1:] or ["all"]
    if "all" in cmds:
        cmds = ["bonds", "dxy", "margin", "futures", "index", "pe", "width", "macro", "ccpi", "etf"]
    for c in cmds:
        print(f"== {c} ==", flush=True)
        try:
            _run(c)
        except Exception as e:
            # 单个数据源失败：打印并继续，其余数据仍可更新（用旧缓存顶上）
            print("[WARN] %s 失败: %s" % (c, str(e)[:120]), flush=True)
            FAILED.append(c)
    if FAILED:
        print("[WARN] 以下数据源未更新（沿用旧缓存）: %s" % ", ".join(FAILED), flush=True)
    # 2026-12-18：把失败写进状态文件，data_check / 看板能报警（以前只打印，没人看见）
    try:
        from pathlib import Path as _P
        import json as _json
        _out = _P(__file__).resolve().parents[1] / "outputs" / "kp" / "fetch_status.json"
        _out.write_text(_json.dumps({"date": date.today().isoformat(), "failed": FAILED,
                                     "cmds": sys.argv[1:] or ["all"]}, ensure_ascii=False), encoding="utf-8")
    except Exception as _e:
        print("[WARN] fetch_status.json 写入失败: %s" % str(_e)[:60])
    print("fetch done, failed=%d" % len(FAILED))