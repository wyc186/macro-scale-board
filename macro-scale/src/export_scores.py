# -*- coding: utf-8 -*-
"""导出各天平最近三天的 T 值，供看板对比。"""
import json, sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "outputs"
KP = OUT / "kp"

NAMES = {"T1": "全球利率与美元", "T3": "杠杆", "T5": "商品", "T4": "内部结构",
         "T4": "资金面", "T2": "估值与风险溢价", "T6": "全球定价（独立）"}


def load(p):
    d = json.loads(p.read_text(encoding="utf-8"))
    out = {}
    for b in d.get("balances", []):
        out[b["id"]] = {"score": b.get("score"), "dir": b.get("direction"),
                        "conf": b.get("confidence"), "layer": b.get("layer", "direction"),
                        "regime": b.get("regime")}
    gp = d.get("global_pricing") or {}
    if gp.get("score") is not None:
        out["T6"] = {"score": gp.get("score"), "dir": gp.get("direction"),
                     "conf": "中", "layer": "direction", "regime": None}
    return out


def validate(files):
    """快照断档必须报错，不能悄悄显示'—'。"""
    from datetime import date, datetime, timedelta
    if len(files) < 3:
        raise SystemExit("[ERROR] 快照不足 3 份，无法做三日对比（找到 %d 份）" % len(files))
    dates = []
    for f in files[-3:]:
        s = f.stem.replace("snapshot_", "")
        dates.append(datetime.strptime(s, "%Y%m%d").date())
    # 1) 最新一份必须是今天（周末允许停留在最近一个交易日）
    today = date.today()
    gap_today = (today - dates[-1]).days
    # 注意：白天重建看板时，夜里 20:00 还没跑，最新快照必然是昨天/上一个交易日。
    # 这不算断档，只提示；真正要报错的是"多天没有快照"（下面那条）。
    if gap_today > 0:
        print("[INFO] 最新快照 %s，距今天 %d 天（白天重建属正常；夜盘后仍未更新才需处理）"
              % (dates[-1], gap_today))
    if gap_today > 4:
        raise SystemExit("[ERROR] 最新快照是 %s，已过期 %d 天 —— 快照没刷新" % (dates[-1], gap_today))
    # 2) 最近三份之间不能断档（跨长假最多容忍 5 天）
    for a, b in zip(dates[:-1], dates[1:]):
        if (b - a).days > 5:
            raise SystemExit("[ERROR] 快照断档：%s -> %s 相隔 %d 天" % (a, b, (b - a).days))


def main():
    files = sorted(OUT.glob("snapshot_*.json"))
    if not files:
        raise SystemExit("[ERROR] 没有任何 snapshot_*.json")
    validate(files)
    today = load(files[-1])
    y1 = load(files[-2]) if len(files) >= 2 else {}
    y2 = load(files[-3]) if len(files) >= 3 else {}

    def d(a, b):
        if a is None or b is None:
            return None
        return round(a - b, 3)

    rows = []
    for k in ["T1", "T3", "T5", "T4", "T2", "T6"]:
        t = today.get(k, {})
        rows.append({
            "id": k, "name": NAMES.get(k, k),
            "score": t.get("score"), "dir": t.get("dir"), "conf": t.get("conf"),
            "layer": t.get("layer"), "regime": t.get("regime"),
            "prev1": y1.get(k, {}).get("score"),
            "prev2": y2.get(k, {}).get("score"),
            "d1": d(t.get("score"), y1.get(k, {}).get("score")),
            "d2": d(t.get("score"), y2.get(k, {}).get("score")),
        })
    out = {"date": files[-1].stem.replace("snapshot_", ""),
           "d1_date": files[-2].stem.replace("snapshot_", "") if len(files) >= 2 else None,
           "d2_date": files[-3].stem.replace("snapshot_", "") if len(files) >= 3 else None,
           "rows": rows}
    (KP / "scores.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    for r in rows:
        print("%-3s %-14s T=%s  d1=%s  d2=%s  %s" % (r["id"], r["name"], r["score"], r["d1"], r["d2"], r["regime"] or ""))


if __name__ == "__main__":
    main()