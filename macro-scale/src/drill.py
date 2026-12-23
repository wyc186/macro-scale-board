# -*- coding: utf-8 -*-
"""每日预测-记分闭环（drill）。

20:00 北京：预测 当晚标普收盘 + 次日上证收盘，写入 outputs/drill_forecasts.csv
次日 16:10：结算，写入 outputs/drill_scores.csv，出记分板

四个预测器并行，谁有用由数据说话：
  F0 基线（昨收不变）
  F1 动量（5 日动量 × 0.25）
  F2 天平/宏观 tilt
  F3 合成（F1/F2 按历史逆 MAE 加权，默认 50/50）

用法：
    python drill.py predict
    python drill.py score
"""
import json
import sys
import time
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import akshare as ak

from config import OUT, RAW, CACHE
from util import with_retry, read_cache

FC = OUT / "drill_forecasts.csv"
SC = OUT / "drill_scores.csv"
US_CODE = ".INX"
CN_CODE = "sh000001"


# ---------------- 数据 ----------------
def _stale(last_ts, kind: str) -> bool:
    """判断缓存是否过期。
    A股：收盘（15:30 后）应含当日；美股：20:00 时最新只可能是上一个交易日。
    """
    now = pd.Timestamp.now()
    today = now.normalize()
    if last_ts.normalize() >= today:
        return False
    if kind == "cn":
        # 15:30 后当日数据应已发布
        if now.hour >= 16 and last_ts.normalize() < today:
            return True
        return (today - last_ts.normalize()).days >= 4
    # us
    last_bday = today - pd.offsets.BDay(1)
    return last_ts.normalize() < last_bday.normalize() or (today - last_ts.normalize()).days >= 4


def us_close() -> pd.Series:
    p = RAW / "index" / "US_INX.pkl"
    if p.exists():
        s0 = pd.read_pickle(p)["close"]
        if not _stale(s0.index.max(), "us"):
            return s0
    df = with_retry(lambda: ak.index_us_stock_sina(symbol=US_CODE))
    df["date"] = pd.to_datetime(df["date"])
    s = df.set_index("date")["close"].astype(float).sort_index()
    s.to_frame("close").to_pickle(p)
    return s


_SPOT_CACHE = {}


def cn_spot_today():
    """收盘后当日收盘价：历史接口要次日才更新，用实时快照补当天。
    进程内缓存 + 重试：同一进程多次调用不应因限流回退到旧值。
    """
    now = pd.Timestamp.now()
    key = str(now.date())
    if key in _SPOT_CACHE:
        return _SPOT_CACHE[key]
    if now.weekday() >= 5 or now.hour * 60 + now.minute < 15 * 60:
        return None, None
    for _ in range(3):
        try:
            s = ak.stock_zh_index_spot_sina()
            row = s[s["代码"] == CN_CODE]
            if len(row):
                v = (now.normalize(), float(row.iloc[0]["最新价"]))
                _SPOT_CACHE[key] = v
                return v
        except Exception:
            time.sleep(1.0)
    return None, None


def cn_close() -> pd.Series:
    p = RAW / "index" / "sh000001.pkl"
    s = None
    if p.exists():
        s0 = pd.read_pickle(p)["close"]
        if not _stale(s0.index.max(), "cn"):
            s = s0
    if s is None:
        df = with_retry(lambda: ak.stock_zh_index_daily(symbol=CN_CODE))
        df["date"] = pd.to_datetime(df["date"])
        s = df.set_index("date")["close"].astype(float).sort_index()
        s.to_frame("close").to_pickle(p)
    # 收盘后补当日
    d, v = cn_spot_today()
    if d is not None and (len(s) == 0 or s.index.max().normalize() < d):
        s = pd.concat([s, pd.Series([v], index=[d])])
    return s


def sigma20(s: pd.Series) -> float:
    r = s.pct_change().dropna().iloc[-20:]
    return float(r.std())


def mom(s: pd.Series, n=5) -> float:
    return float(s.iloc[-1] / s.iloc[-1 - n] - 1)


# ---------------- 预测 ----------------
def tilt_cn():
    """天平方向 tilt：D × (2R-1)，范围 [-1,1]。"""
    snap = sorted(OUT.glob("snapshot_*.json"))
    if not snap:
        return 0.0, {}
    d = json.loads(snap[-1].read_text(encoding="utf-8"))
    c = d["composite"]
    if c["R"] is None or c["N"] <= 2:
        return 0.0, {"reason": "LOW_COVERAGE"}
    return float(c["D"] * (2 * c["R"] - 1)), {"R": c["R"], "D": c["D"], "N": c["N"], "scenario": c["scenario"]}


def pm_p_up():
    """Polymarket 上"标普今日 Up"的实时概率（20:00 决策时点）。"""
    import requests
    try:
        r = requests.get("https://gamma-api.polymarket.com/public-search",
                         params={"q": "S&P 500 (SPX) Up or Down", "limit": 10},
                         headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
        evs = r.json().get("events", [])
        today = pd.Timestamp.now(tz="Asia/Shanghai").tz_convert("America/New_York").date()
        for e in evs:
            ed = pd.Timestamp(e.get("endDate")).tz_convert("America/New_York").date()
            if ed != today:
                continue
            for m in e.get("markets", []):
                pr = json.loads(m["outcomePrices"]) if isinstance(m["outcomePrices"], str) else m["outcomePrices"]
                return float(pr[0]), {"slug": e.get("slug"), "vol24": m.get("volume24hr")}
    except Exception as ex:
        return None, {"error": str(ex)[:80]}
    return None, {"error": "no market for today"}


def tilt_us():
    """美股 tilt：美元走强/利率上行 -> 负；用 20 日变化做 z 分数。"""
    try:
        bonds = read_cache("bonds")
        dxy = read_cache("dxy")["dxy"].dropna()
        # 美债收益率常比中国数据晚一天：最后一行可能是 NaN，必须 dropna 后再取，
        # 否则 tilt 会变成 NaN（12-14 就是这样）
        u10 = bonds["us10"].dropna()
        if len(u10) < 21 or len(dxy) < 21:
            return 0.0, {"error": "insufficient data"}
        z_usd = float((dxy.iloc[-1] / dxy.iloc[-21] - 1) / (dxy.pct_change().iloc[-60:].std() * np.sqrt(20)))
        chg10 = float(u10.iloc[-1] - u10.iloc[-21])
        z_rate = chg10 / 20.0
        return float(np.clip(-0.5 * z_usd - 0.5 * z_rate, -1, 1)), {"z_usd": round(z_usd, 2), "us10_20d_bp": round(chg10, 1)}
    except Exception as e:
        return 0.0, {"error": str(e)[:60]}


def weights() -> tuple:
    """F1/F2 权重：历史逆 MAE，样本 <20 时 50/50。"""
    if not SC.exists():
        return 0.5, 0.5
    d = pd.read_csv(SC)
    if len(d) < 20:
        return 0.5, 0.5
    mae1 = (d["f1"] - d["actual"]).abs().mean()
    mae2 = (d["f2"] - d["actual"]).abs().mean()
    if mae1 + mae2 == 0:
        return 0.5, 0.5
    w1 = (1 / mae1) / (1 / mae1 + 1 / mae2)
    return round(w1, 3), round(1 - w1, 3)


def make_forecasts(last: float, s: pd.Series, tilt: float, w1: float):
    sig = sigma20(s)
    m5 = mom(s)
    f0 = last
    f1 = last * (1 + 0.25 * m5)
    f2 = last * (1 + tilt * 0.5 * sig)
    f3 = w1 * f1 + (1 - w1) * f2
    band = 1.28 * sig * last
    return {"f0": f0, "f1": f1, "f2": f2, "f3": f3,
            "sigma20": sig, "mom5": m5, "band_low": f3 - band, "band_high": f3 + band}


def f4_from_pm(last, s, p_up):
    """F4：Polymarket 隐含概率映射成点位。
    标定自 287 个交易日：ret ≈ (p-0.5)×1.5%（收缩，防极端）。
    """
    if p_up is None:
        return None
    sig = sigma20(s)
    ret = float(np.clip((p_up - 0.5) * 1.5, -1.0, 1.0)) / 100.0
    return last * (1 + ret)


def predict():
    today = date.today()
    us = us_close()
    cn = cn_close()
    t_us, meta_us = tilt_us()
    t_cn, meta_cn = tilt_cn()
    w1, w2 = weights()

    # 美股：今晚这一场（数据商记为今天日期）
    last_us = float(us.iloc[-1])
    fu = make_forecasts(last_us, us, t_us, w1)
    p_up, pm_meta = pm_p_up()
    fu["f4"] = f4_from_pm(last_us, us, p_up)

    # T6 全球定价 + 跨资产背离（只记录，不进 F0-F4 合成）
    try:
        import pm_t6
        t6 = pm_t6.t6()
        div = pm_t6.divergence() or {}
        crypto_p = next((s["value"] for s in t6.get("subs", [])
                         if "加密" in s["name"]), None)
        t6_ctx = {"t6_score": t6.get("score"), "t6_dir": t6.get("direction"),
                  "crypto_p": crypto_p, "div_state": div.get("state"),
                  "div_val": div.get("btc_minus_spx")}
    except Exception as e:
        t6_ctx = {"t6_score": None, "t6_dir": None, "crypto_p": None,
                  "div_state": f"ERR:{str(e)[:40]}", "div_val": None}

    # A股：下一个交易日（工作日近似，节假日由结算端跳过）
    # 15:00 前运行 = 今日未收盘，目标应为"今天"；收盘后才是"下一个交易日"
    now = pd.Timestamp.now()
    if now.weekday() < 5 and now.hour * 60 + now.minute < 15 * 60:
        target_cn = pd.Timestamp(today).date()
    else:
        target_cn = (pd.Timestamp(today) + pd.offsets.BDay(1)).date()
    last_cn = float(cn.iloc[-1])
    fc = make_forecasts(last_cn, cn, t_cn, w1)

    rows = [
        dict(run_date=today, target="S&P500", target_date=today, last=last_us,
             f0=fu["f0"], f1=fu["f1"], f2=fu["f2"], f3=fu["f3"],
             f4=fu.get("f4"), p_pm=p_up, **t6_ctx,
             band_low=fu["band_low"], band_high=fu["band_high"],
             sigma20=round(fu["sigma20"], 4), mom5=round(fu["mom5"], 4),
             tilt=round(t_us, 3), w1=w1,
             meta=json.dumps({**meta_us, "pm": pm_meta}, ensure_ascii=False)),
        dict(run_date=today, target="上证综指", target_date=target_cn, last=last_cn,
             f0=fc["f0"], f1=fc["f1"], f2=fc["f2"], f3=fc["f3"], f4=None, p_pm=None, **t6_ctx,
             band_low=fc["band_low"], band_high=fc["band_high"],
             sigma20=round(fc["sigma20"], 4), mom5=round(fc["mom5"], 4),
             tilt=round(t_cn, 3), w1=w1, meta=json.dumps(meta_cn, ensure_ascii=False)),
    ]
    df = pd.DataFrame(rows)
    if FC.exists():
        old = pd.read_csv(FC)
        old = old[~((old["run_date"] == str(today)) & (old["target"].isin(df["target"])))]
        df = pd.concat([old, df], ignore_index=True)
    df.to_csv(FC, index=False, encoding="utf-8-sig")
    print(df[["run_date", "target", "target_date", "last", "f1", "f2", "f3",
              "band_low", "band_high", "tilt"]].to_string(index=False))
    return df


# ---------------- 结算 ----------------
def score():
    if not FC.exists():
        print("no forecasts")
        return
    fc = pd.read_csv(FC)
    us = us_close()
    cn = cn_close()
    us_d = {d.date(): v for d, v in us.items()}
    cn_d = {d.date(): v for d, v in cn.items()}

    rows = []
    for _, r in fc.iterrows():
        td = pd.Timestamp(r["target_date"]).date()
        px = us_d.get(td) if r["target"] == "S&P500" else cn_d.get(td)
        if px is None:
            continue
        act = float(px)
        rows.append(dict(run_date=r["run_date"], target=r["target"], target_date=td,
                         last=r["last"], actual=act,
                         f0=r["f0"], f1=r["f1"], f2=r["f2"], f3=r["f3"],
                         band_low=r["band_low"], band_high=r["band_high"]))
    if not rows:
        print("nothing resolved yet")
        return
    d = pd.DataFrame(rows).drop_duplicates(subset=["run_date", "target"], keep="last")
    d.to_csv(SC, index=False, encoding="utf-8-sig")

    # 记分板
    print(f"样本：{d.groupby('target').size().to_dict()}")
    for tgt, g in d.groupby("target"):
        g = g.copy()
        g["act_ret"] = g["actual"] / g["last"] - 1
        print()
        print(f"== {tgt}（n={len(g)}）==")
        hdr = f"{'模型':6s} {'MAE(点)':>9s} {'MAE(%)':>8s} {'方向命中':>8s}"
        print(hdr)
        models = ["f0", "f1", "f2", "f3"] + (["f4"] if "f4" in g and g["f4"].notna().any() else [])
        for m in models:
            if g[m].isna().all():
                continue
            gg = g.dropna(subset=[m])
            e = (gg[m] - gg["actual"]).abs()
            mae = e.mean()
            mape = (e / gg["actual"]).mean() * 100
            # F0 恒等于昨收，方向命中天然为 0，不参与方向统计
            if m == "f0":
                hit_s = "   —  "
            else:
                hit = (np.sign(gg[m] - gg["last"]) == np.sign(gg["actual"] - gg["last"])).mean() * 100
                hit_s = f"{hit:6.1f}%"
            print(f"{m:6s} {mae:9.2f} {mape:8.3f} {hit_s}")
    return d




# ---------------- 月度预测（滚动修正） ----------------
MFC = OUT / "monthly_forecasts.csv"
MSC = OUT / "monthly_scores.csv"


def month_end(date_ref) -> "pd.Timestamp":
    """当月最后一个工作日（节假日由结算端跳过）。"""
    ts = pd.Timestamp(date_ref)
    e = ts + pd.offsets.MonthEnd(0)
    while e.weekday() >= 5:
        e -= pd.Timedelta(days=1)
    return e


def monthly_stats(s: pd.Series, window=60):
    """历史月度均值与波动：滚动 60 个月（5 年），与分位窗口一致。
    不用全历史——1990s 与 2010s 的波动不可同日而语。
    """
    m = s.resample("ME").last().pct_change().dropna().iloc[-window:]
    return float(m.mean()), float(m.std()), int(len(m))


def predict_monthly():
    today = pd.Timestamp(date.today())
    me = month_end(today)
    days_left = len(pd.bdate_range(today + pd.Timedelta(days=1), me))
    r = days_left / 21.0

    us, cn = us_close(), cn_close()
    t_us, _ = tilt_us()
    t_cn, _ = tilt_cn()
    rows = []
    for target, s, tilt in [("S&P500", us, t_us), ("上证综指", cn, t_cn)]:
        last = float(s.iloc[-1])
        mu, sig, n = monthly_stats(s)
        live = last * (1 + mu * r + tilt * 0.5 * sig * np.sqrt(r))
        band = 1.28 * sig * np.sqrt(r)
        # 冻结版：当月第一次记录的值，之后不变
        freeze = live
        if MFC.exists():
            old = pd.read_csv(MFC)
            same = old[(old["target"] == target) &
                       (pd.to_datetime(old["target_date"]).dt.to_period("M") == me.to_period("M"))]
            if len(same):
                freeze = float(same.iloc[0]["v_freeze"])
        rows.append(dict(run_date=today.date(), target=target, target_date=me.date(),
                         last=last, days_left=days_left, mu=round(mu, 4), sigma_m=round(sig, 4),
                         tilt=round(tilt, 3), v_live=round(live, 2),
                         v_freeze=round(freeze, 2),
                         band_low=round(live * (1 - band), 2), band_high=round(live * (1 + band), 2)))
    df = pd.DataFrame(rows)
    if MFC.exists():
        old = pd.read_csv(MFC)
        old = old[~((old["run_date"] == str(today.date())) & (old["target"].isin(df["target"])))]
        df = pd.concat([old, df], ignore_index=True)
    df.to_csv(MFC, index=False, encoding="utf-8-sig")
    print()
    print("[月度]")
    print(df[["target", "target_date", "last", "days_left", "v_freeze", "v_live",
              "band_low", "band_high", "tilt"]].to_string(index=False))
    return df


def score_monthly():
    if not MFC.exists():
        return
    d = pd.read_csv(MFC)
    d["target_date"] = pd.to_datetime(d["target_date"])
    us, cn = us_close(), cn_close()
    resolved = []
    for target, s in [("S&P500", us), ("上证综指", cn)]:
        g = d[d["target"] == target]
        for tdate, gg in g.groupby("target_date"):
            if tdate.date() not in {x.date() for x in s.index}:
                continue
            act = float(s.loc[str(tdate.date())])
            lastrow = gg.sort_values("run_date").iloc[-1]
            resolved.append(dict(target=target, target_date=tdate.date(), actual=act,
                                 v_freeze=lastrow["v_freeze"], v_live=lastrow["v_live"],
                                 last_close=lastrow["last"], n_days=len(gg)))
    if not resolved:
        print("monthly: nothing resolved yet")
        return
    r = pd.DataFrame(resolved)
    r.to_csv(MSC, index=False, encoding="utf-8-sig")
    for target, g in r.groupby("target"):
        print(f"== 月度 {target}（n={len(g)} 个月）==")
        for m in ["v_freeze", "v_live"]:
            print(f"  {m:9s} MAE={((g[m]-g['actual']).abs()).mean():9.2f}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "predict"
    if cmd == "predict":
        predict()
        predict_monthly()
    else:
        score()
        score_monthly()