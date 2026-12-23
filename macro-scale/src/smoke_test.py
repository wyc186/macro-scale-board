# -*- coding: utf-8 -*-
"""smoke_test：口径一致性 / 无前视 / 可复现。"""
import json
import sys
from pathlib import Path

import pandas as pd

from config import OUT, COMMODITY_POOL
from util import pct_of

FAILED = []


def chk(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        FAILED.append(msg)


def main():
    f = sorted(OUT.glob("snapshot_*.json"))[-1]
    snap = json.loads(Path(f).read_text(encoding="utf-8"))
    as_of = pd.Timestamp(snap["as_of"])

    for b in snap["balances"]:
        w = sum(s["weight"] for s in b["subs"])
        chk(abs(w - 1.0) < 1e-6, f"{b['id']} 权重和=1（{w}）")
        chk(-1.0 <= b["score"] <= 1.0, f"{b['id']} 得分在 [-1,1]（{b['score']}）")
        for s in b["subs"]:
            chk(s["pct"] is None or 0 <= s["pct"] <= 100, f"{b['id']}/{s['name']} 分位合法")
            chk(s["score"] in (-1, 0, 1), f"{b['id']}/{s['name']} 打分三档")
            if s.get("last_date"):
                chk(pd.Timestamp(s["last_date"]) <= as_of + pd.Timedelta(days=1),
                    f"{b['id']}/{s['name']} 无前视（{s['last_date']}）")

    c = snap["composite"]
    chk(0.5 <= c["R"] <= 1.0, f"共振度在 [0.5,1]（{c['R']}）")
    chk(c["D"] in (-1, 0, 1), "方向合法")

    chk(len(COMMODITY_POOL) == 21, "商品池 21 个")
    chk(pct_of(5, pd.Series([1, 2, 3, 4, 5])) == 90.0, "分位函数边界（最高值=90）")

    print()
    if FAILED:
        print(f"{len(FAILED)} 项失败")
        sys.exit(1)
    print("全部通过")


if __name__ == "__main__":
    main()
