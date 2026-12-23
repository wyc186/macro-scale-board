# -*- coding: utf-8 -*-
"""进度体检：给"该提醒什么"提供依据，不负责判断该不该提醒。

输出：日度样本、月度样本、到里程碑还差多少、有没有该管的事。
"""
import sys
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "outputs"

# 里程碑阈值（写在 REMINDERS.md，改这里要同步改那里）
DAILY_N = 60        # 日度预测：能下结论
MONTHLY_N = 12      # 月度预测：能比较 v_live / v_freeze


def main():
    L = []
    sc = OUT / "drill_scores.csv"
    if sc.exists():
        d = pd.read_csv(sc)
        n_spx = int((d.target == "S&P500").sum())
        n_cn = int((d.target == "上证综指").sum())
    else:
        n_spx = n_cn = 0

    mf = OUT / "monthly_forecasts.csv"
    month_n = 0
    if mf.exists():
        m = pd.read_csv(mf)
        month_n = int(m["target_date"].nunique())

    L.append(f"日度样本：标普 {n_spx}/{DAILY_N}，上证 {n_cn}/{DAILY_N}")
    L.append(f"月度样本：{month_n}/{MONTHLY_N} 个月")

    alerts = []
    if max(n_spx, n_cn) >= DAILY_N:
        alerts.append(f"日度已达 {DAILY_N} 样本 -> 该决定：是否回看 F1-F4 优劣、是否启动 v2")
    if month_n >= MONTHLY_N:
        alerts.append(f"月度已达 {MONTHLY_N} 个月 -> 比较 v_live 与 v_freeze 的 MAE")
    if max(n_spx, n_cn) == DAILY_N - 10:
        alerts.append("日度还有 10 个样本到线，可以开始预写评估口径")
    if month_n == MONTHLY_N - 2:
        alerts.append("月度还有 2 个月到线")

    # 数据健康
    try:
        from util import read_cache
        b = read_cache("bonds")
        if b is not None:
            last = b.index.max()
            gap = (pd.Timestamp.now().normalize() - last.normalize()).days
            if gap > 3:
                alerts.append(f"利率数据已滞后 {gap} 天（最后 {last.date()}），检查取数")
    except Exception:
        pass

    L.append("")
    L.append("需要提醒：" if alerts else "暂无需要提醒的事项")
    for a in alerts:
        L.append(f"  - {a}")
    print("\n".join(L))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
