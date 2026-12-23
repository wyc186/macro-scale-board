# -*- coding: utf-8 -*-
"""全链路预演：盘口 -> T6 -> 方向 -> 下单参数。只打印，不下单。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pm_live        # noqa
import pm_t6          # noqa

TH = 0.34
NOTIONAL = 15
MIN_NOTIONAL = 10
SZ_DEC = {"SPX": 3, "GOLD": 4, "BTC": 5}


def s(x):
    return max(-1.0, min(1.0, (x - 0.5) * 2))


def size_for(asset, px):
    step = 10 ** (-SZ_DEC[asset])
    sz = max(step, round((NOTIONAL / px) / step) * step)
    while sz * px < MIN_NOTIONAL:
        sz = round(sz + step, SZ_DEC[asset])
    return round(sz, SZ_DEC[asset])


def main():
    print("=" * 76)
    print("第 1 步：取盘口（各品种在自己时点的 Up 概率）")
    print("=" * 76)
    odds, meta = {}, {}
    for a in ["BTC", "SPX", "GOLD"]:
        try:
            lm = pm_live.live_market(a)
            odds[a] = float(lm["p"])
            meta[a] = lm
            print("  %-5s p=%.3f  结算 %s  成交 %.0f USD" % (a, odds[a], lm["end"], float(lm.get("vol24") or 0)))
        except Exception as e:
            print("  %s: 取数失败 %s" % (a, e))

    print()
    print("=" * 76)
    print("第 2 步：T6 三个子信号（统一换算成「风险端+ / 避险端-」）")
    print("=" * 76)
    t = pm_t6.t6()
    for x in t["subs"]:
        print("  %-30s 盘口 %.3f -> 得分 %+.2f" % (x["name"], x["value"], x["score"]))
    print("  %-30s %13s -> %+.3f  (方向 %d)" % ("合成 T6", "", t["score"], t["direction"]))

    print()
    print("=" * 76)
    print("第 3 步：黄金的反转符号（最容易绕晕的地方）")
    print("=" * 76)
    gp = odds.get("GOLD")
    if gp is not None:
        print("  黄金自己的盘口 p=%.3f -> 直接交易：%s（p 就是黄金涨的概率）" % (gp, "做多" if gp > .5 else "做空"))
        print("  在 T6 里黄金是避险反指：p 低=黄金跌=风险偏好强 -> 贡献 %+.2f" % (s(gp) * -1))
        print("  两个用途符号相反：交易黄金用原始 p；判断风险偏好用反向")

    print()
    print("=" * 76)
    print("第 4 步：下单参数（按参考价预演，未连接交易所）")
    print("=" * 76)
    px = {"SPX": 7221.0, "GOLD": 3773.0, "BTC": 46000.0}
    for a in ["BTC", "SPX", "GOLD"]:
        p = odds.get(a)
        if p is None:
            continue
        side = "做多" if p >= 0.75 else ("做空" if p <= 0.25 else "不动")
        sz = size_for(a, px[a])
        print("  %-5s p=%.3f -> %-4s sz=%s 名义≈%.2f USD  阈值0.75/0.25  %s"
              % (a, p, side, sz, sz * px[a], "触发" if side != "不动" else "未触发"))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()