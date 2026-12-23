# -*- coding: utf-8 -*-
"""给 hyperliquid 交易脚本生成信号文件（Python 取数，Node 执行）。

输出：hyperliquid/signals.json
  { ts, assets: { SPX: {p, dir, trade}, GOLD: {...}, BTC: {...} } }
"""
import json
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pm_live import live_market           # noqa
import csv

HI, LO = 0.75, 0.25
MAP = {"SPX": "SPX", "GOLD": "GOLD", "BTC": "BTC"}
OUT = Path(__file__).resolve().parents[3] / "hyperliquid" / "signals.json"
HIST = OUT.parent / "signals_history.csv"


def main():
    out = {"ts": datetime.now().isoformat(timespec="seconds"), "assets": {}}
    for key in MAP:
        try:
            lm = live_market(key)
            p = float(lm["p"]) if lm else None
            err = None
        except Exception as e:
            p = None
            lm = {}
            err = str(e)[:80]
        if p is None:
            # 必须区分「市场不存在」和「取不到数据」：
            # 前者是交易所停发，后者是网络/接口故障，不能混为一谈
            out["assets"][key] = {"p": None, "dir": "none", "trade": False,
                                  "note": ("network error: " + err) if err else "no market",
                                  "error": err}
            continue
        # 盘口已结算 -> p 是结果，不是预测，必须丢弃
        closed = False
        try:
            end_dt = datetime.fromisoformat(str(lm.get("end")).replace("Z", "+00:00"))
            closed = end_dt <= datetime.now(timezone.utc)
        except Exception:
            pass
        # 决策窗口：end - 9h 前后 45 分钟内才算"事前信号"，否则是事后读数
        off_window = True
        try:
            end_dt = datetime.fromisoformat(str(lm.get("end")).replace("Z", "+00:00"))
            center = end_dt - timedelta(hours=9)
            off_window = abs((datetime.now(timezone.utc) - center).total_seconds()) > 45 * 60
        except Exception:
            pass
        if closed or off_window:
            out["assets"][key] = {"p": round(p, 3), "dir": "none", "trade": False,
                                  "note": "closed" if closed else "off-window (非决策时点，不记录)",
                                  "title": lm.get("title"), "end": lm.get("end"),
                                  "slug": lm.get("slug"), "closed": True}
            continue
        d = "long" if p >= HI else ("short" if p <= LO else "none")
        out["assets"][key] = {"p": round(p, 3), "dir": d, "trade": d != "none",
                              "title": lm.get("title"), "end": lm.get("end"),
                              "slug": lm.get("slug"), "vol24": lm.get("vol24")}
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    # 记录每次决策，供事后对账（不管有没有交易）
    new_file = not HIST.exists()
    with HIST.open("a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow(["ts", "date", "asset", "p", "end", "slug"])
        for k, v in out["assets"].items():
            if v.get("p") is None or v.get("closed"):
                continue
            w.writerow([out["ts"], out["ts"][:10], k, v["p"], v.get("end"), v.get("slug", "")])
    errs = [k for k, v in out["assets"].items() if v.get("error")]
    if errs:
        # 取数失败必须显式报出，不能让调度任务看起来像"今天没信号"
        print("[ERROR] 取数失败：%s —— 这是网络/接口故障，不是市场停发" % ", ".join(errs))
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())