# -*- coding: utf-8 -*-
"""把 snapshot json 渲染成 Markdown 仪表盘。"""
import json
import sys
from pathlib import Path

# Windows 控制台默认 GBK，统一改 UTF-8，避免 ⁺/− 等字符炸掉
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

from config import OUT

DIR_TXT = {1: "风险端 +1", -1: "避险端 -1", 0: "中性 0"}


def render(snap):
    b = snap["balances"]
    c = snap["composite"]
    v = snap["validation"]
    L = []
    L.append(f"# 多天平仪表盘 · {snap['as_of']}")
    L.append("")
    L.append(f"> 生成：{snap['generated']} ｜ 规则版本：v1.3 ｜ 口径：滚动 5 年分位（1250 交易日）")
    L.append("")
    L.append("## 一、总表")
    L.append("")
    L.append("| 天平 | 得分 T | 方向 | 置信度 | 最新日期 |")
    L.append("|---|---|---|---|---|")
    for x in b:
        L.append(f"| **{x['id']} {x['name']}** | {x['score']:+.2f} | {DIR_TXT[x['direction']]} | {x['confidence']} | {x['last_date']} |")
    L.append("")
    L.append(f"**共振度 R = {c['R']:.3f}**（W⁺={c['Wp']}, W⁻={c['Wm']}, 计分天平 N={c['N']}）"
             f" → 方向 D={c['D']:+d}，情景：**{c['scenario']}**")
    L.append("")
    L.append("## 二、逐架明细")
    for x in b:
        L.append("")
        L.append(f"### {x['id']} {x['name']} — T={x['score']:+.2f}，{DIR_TXT[x['direction']]}，置信度 {x['confidence']}")
        L.append("")
        L.append("| 子信号 | 读数 | 分位 | n | 得分 | 规则 |")
        L.append("|---|---|---|---|---|---|")
        for s in x["subs"]:
            pct = f"{s['pct']:.1f}" if s["pct"] is not None else "—"
            val = s["value"] if s["value"] is not None else "—"
            L.append(f"| {s['name']} | {val} | {pct} | {s['n']} | {s['score']:+d} | {s['rule']} |")
        if x.get("trigger"):
            L.append("")
            L.append(f"触发器：**{x['trigger']}**")
        if x.get("base"):
            bs = x["base"]
            L.append("")
            L.append(f"底座证据：**{bs['n_hold']}/4 成立**" + ("（**底座重塑**）" if bs["rebuild"] else "（未达 3 条，不重塑）"))
            for e in bs["evidence"]:
                mark = "✔" if e["hold"] is True else ("✘" if e["hold"] is False else "?")
                L.append(f"- {mark} {e['name']}（{e['value']}）")
    L.append("")
    L.append("## 三、校验层（培风客方法）")
    L.append("")
    tr, wd, rg, an, ev = v["triple"], v["width"], v["risk_gate"], v["analog"], v["events"]
    L.append(f"- 三重共振：**{tr.get('status')}**" +
             (f"（商品情绪 {tr.get('pct_sent')} / CTA {tr.get('pct_cta')} / 宏观情绪 {tr.get('pct_macro')}）" if tr.get("pct_sent") else ""))
    L.append(f"- 宽度分歧：**{wd.get('status')}**（gap={wd.get('gap')}, 分位={wd.get('gap_rank')}）")
    L.append(f"- 历史类比：**{an.get('status')}** — {an.get('reason','')}")
    L.append(f"- 风险闸门：**{rg.get('status')}**" + (f"（{','.join(rg.get('triggers', []))}）" if rg.get("triggers") else ""))
    L.append(f"- 事件优先序：**{ev.get('status')}**")
    L.append(f"- **仓位系数 = {v['position_multiplier']}**")
    for n in v["notes"]:
        L.append(f"  - {n}")
    L.append("")
    L.append("## 四、T6 全球定价（独立，参与共振度）")
    gp = snap.get("global_pricing") or {}
    if gp.get("subs"):
        L.append("")
        L.append(f"**T6 = {gp['score']:+.2f}，方向 {gp['direction']:+d}，置信度 {gp['confidence']}**（{gp.get('date')}）")
        L.append("")
        L.append("| 子信号 | 盘口概率 | 得分 | 权重 |")
        L.append("|---|---|---|---|")
        for s in gp["subs"]:
            L.append(f"| {s['name']} | {s['value']} | {s['score']:+.2f} | {s['weight']} |")
        L.append("")
        L.append(f"> {gp.get('note','')}")
    div = snap.get("divergence")
    if div:
        L.append("")
        L.append(f"跨资产定价背离：**{div['state']}**（BTC−SPX = {div['btc_minus_spx']:+.3f}）")
    pol = snap.get("policy_pricing") or {}
    if pol.get("dist"):
        L.append("")
        L.append(f"政策定价（{pol['title']}）：隐含变动 **{pol['expected_bp']:+.1f}bp**")
        dist = "；".join(f"{k} {v*100:.1f}%" for k, v in pol["dist"].items())
        L.append("")
        L.append(f">{dist}")
    L.append("")
    L.append("## 五、口径与限制")
    L.append("- ETF 净流入仅覆盖上交所股票型 ETF（深市无历史份额）；净值用收盘价近似。")
    L.append("- 隐含 EPS = 指数点位 ÷ 滚动 PE，月频。")
    L.append("- 市场宽度分母用当前上市家数 5400（近似）。")
    L.append("- 校验层依赖本地 kp_workbench 复刻数据；拉取失败会标 DISABLED。")
    return "\n".join(L)


if __name__ == "__main__":
    f = sys.argv[1] if len(sys.argv) > 1 else sorted(OUT.glob("snapshot_*.json"))[-1]
    snap = json.loads(Path(f).read_text(encoding="utf-8"))
    md = render(snap)
    out = Path(f).with_suffix(".md")
    out.write_text(md, encoding="utf-8")
    print(md)
