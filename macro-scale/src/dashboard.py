# -*- coding: utf-8 -*-
"""生成单文件仪表盘：outputs/dashboard.html（无外部依赖，可直接双击打开）。

每次跑完日常任务后调用：python dashboard.py
"""
import csv
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
HL = ROOT.parents[1] / "hyperliquid"


def read_csv(p):
    try:
        with open(p, encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))
    except Exception:
        return []


def latest_snapshot():
    fs = sorted(OUT.glob("snapshot_*.json"))
    if not fs:
        return {}
    return json.loads(fs[-1].read_text(encoding="utf-8"))


def fmt(v, n=2):
    try:
        return f"{float(v):.{n}f}"
    except Exception:
        return "—"


def card(title, value, sub="", cls=""):
    return f'<div class="card {cls}"><div class="t">{title}</div><div class="v">{value}</div><div class="s">{sub}</div></div>'


def table(headers, rows, cls=""):
    h = "".join(f"<th>{x}</th>" for x in headers)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'


def build():
    snap = latest_snapshot()
    bal = snap.get("balances", [])
    comp = snap.get("composite", {})
    gp = snap.get("global_pricing", {})
    div = snap.get("divergence", {})
    quad = snap.get("quadrant", {})
    pol = snap.get("policy_pricing", {})

    scores = read_csv(OUT / "drill_scores.csv")
    fc = read_csv(OUT / "drill_forecasts.csv")
    three = read_csv(OUT / "three_way.csv")
    monthly = read_csv(OUT / "monthly_forecasts.csv")
    outcomes = read_csv(HL / "outcomes.csv") if HL.exists() else []
    trades = []
    tp = HL / "trades.log"
    if tp.exists():
        trades = tp.read_text(encoding="utf-8").strip().splitlines()[-15:]

    # —— 天平卡片
    bal_rows = []
    for b in bal:
        d = {1: "风险端 +1", -1: "避险端 −1", 0: "中性 0"}[b["direction"]]
        bal_rows.append([f"<b>{b['id']}</b> {b['name']}", fmt(b["score"]), d, b["confidence"], b["last_date"]])

    base_html = ""
    for b in bal:
        if b.get("base"):
            ev = b["base"]["evidence"]
            items = "".join(
                f'<li>{"✔" if e["hold"] is True else ("✘" if e["hold"] is False else "?")} {e["name"]}（{e["value"]}）</li>'
                for e in ev)
            base_html += f'<div class="mini"><b>{b["id"]} 底座证据 {b["base"]["n_hold"]}/4</b><ul>{items}</ul></div>'

    # —— 记分板
    sb = {}
    for r in scores:
        t = r["target"]
        sb.setdefault(t, []).append(r)
    score_rows = []
    for t, rows in sb.items():
        n = len(rows)
        for m in ["f0", "f1", "f2", "f3", "f4"]:
            vals = [(float(r[m]), float(r["actual"]), float(r["last"])) for r in rows if r.get(m) not in ("", "nan", None)]
            if not vals:
                continue
            mae = sum(abs(a - b) for a, b, _ in vals) / len(vals)
            hit = sum(1 for a, b, l in vals if (a - l) * (b - l) >= 0) / len(vals) * 100
            score_rows.append([t if m == "f0" else "", m.upper(), f"{mae:.2f}", f"{hit:.0f}%", n])

    # —— 三方
    tw_rows = []
    for r in three:
        tw_rows.append([r["target_date"], fmt(r.get("p_pm"), 3), fmt(r.get("ret_poly"), 4),
                        fmt(r.get("ret_f3"), 4), fmt(r.get("ret_f4"), 4), fmt(r.get("ret_actual"), 4)])

    # —— 月度
    mo_rows = []
    seen = set()
    for r in monthly:
        k = (r["target"], r["target_date"])
        if k in seen:
            continue
        seen.add(k)
        mo_rows.append([r["target"], r["target_date"], fmt(r["v_freeze"]), fmt(r["v_live"]),
                        f'{fmt(r["band_low"])} – {fmt(r["band_high"])}'])

    # —— 对账
    oc_rows = [[r["date"], r["asset"], fmt(r["p"], 3), "涨" if r["actual_up"] == "1" else "跌",
                "✓" if r["hit"] == "1" else "✗", fmt(r["strength"], 3), r["would_be"]] for r in outcomes[-15:]]
    hit_all = sum(1 for r in outcomes if r["hit"] == "1")
    strong = [r for r in outcomes if float(r["strength"]) >= 0.25]
    hit_s = sum(1 for r in strong if r["hit"] == "1")

    R_val = comp.get("R", 0)
    D = comp.get("D", 0)
    scenario = comp.get("scenario", "—")
    cls = "good" if scenario.startswith("单边") else "warn"

    html = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>多天平 · 交易仪表盘 {snap.get('as_of','')}</title>
<style>
:root{{--bg:#0e1116;--card:#171b22;--line:#252b35;--fg:#e6e8eb;--mut:#8b93a1;--up:#3fb950;--dn:#f85149;--warn:#d29922}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--fg);font:14px/1.6 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif;padding:24px}}
h1{{font-size:20px;margin:0 0 4px}} .sub{{color:var(--mut);font-size:12px;margin-bottom:20px}}
h2{{font-size:15px;margin:28px 0 12px;padding-left:8px;border-left:3px solid #2f81f7}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px}}
.card .t{{color:var(--mut);font-size:12px}} .card .v{{font-size:24px;font-weight:600;margin:6px 0}}
.card .s{{color:var(--mut);font-size:12px}}
.card.good{{border-color:#1f6f3a}} .card.warn{{border-color:#7a5a12}}
table{{width:100%;border-collapse:collapse;background:var(--card);border-radius:10px;overflow:hidden;font-size:13px}}
th,td{{padding:8px 10px;text-align:left;border-bottom:1px solid var(--line)}}
th{{color:var(--mut);font-weight:500;font-size:12px;background:#12161c}}
tr:last-child td{{border-bottom:none}}
.mini{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px;margin-top:10px}}
.mini ul{{margin:6px 0 0 0;padding-left:18px;color:var(--mut);font-size:12px}}
.log{{background:#0b0e12;border:1px solid var(--line);border-radius:10px;padding:12px;font:12px/1.6 Consolas,monospace;color:#9aa4b2;white-space:pre-wrap;max-height:240px;overflow:auto}}
.grid2{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}
@media(max-width:800px){{.grid2{{grid-template-columns:1fr}}}}
</style></head><body>
<h1>多天平 · 交易仪表盘</h1>
<div class="sub">生成于 {datetime.now():%Y-%m-%d %H:%M}（北京）｜ 规则 v1.3 ｜ 快照 {snap.get('as_of','—')}</div>

<div class="cards">
{card("共振度 R", fmt(R_val,3), f"W⁺={comp.get('Wp','—')} W⁻={comp.get('Wm','—')} N={comp.get('N','—')}")}
{card("方向 D", {1:"+1 风险端",-1:"−1 避险端",0:"0 中性"}.get(D,"—"), scenario, cls)}
{card("T6 全球定价", fmt(gp.get("score",0),2), f"{gp.get('confidence','—')} · 独立参与共振", "")}
{card("跨资产背离", div.get("btc_minus_spx","—"), div.get("state","—"), "")}
{card("政策定价", f"{fmt(pol.get('expected_bp'),1)}bp", pol.get("title","—"), "")}
{card("象限置信度", (f"{quad.get('level')} 级" if quad.get("valid") else "窗口外"),
      (f"命中 {fmt(quad.get('p_hit')*100,0)}% · {quad.get('agreement')}" if quad.get("valid") else "不在决策窗口，p 已含结果"), "")}
</div>

<h2>六架天平</h2>
{table(["天平","T","方向","置信度","最新数据"], bal_rows)}
{base_html}

<h2>每日预测记分板</h2>
{table(["标的","模型","MAE(点)","方向命中","样本"], score_rows)}
<div class="sub">F0 是基线（昨收不变），不参与方向统计。</div>

<h2>三方对照：盘口 / 模型 / 实际</h2>
{table(["日期","盘口 p","盘口隐含","F3","F4","实际"], tw_rows) if tw_rows else '<div class="sub">暂无已结算样本</div>'}

<h2>月度预测</h2>
{table(["标的","目标日","v_freeze","v_live","80% 区间"], mo_rows)}

<h2>盘口对账（不管有没有交易）</h2>
{table(["日期","标的","p","实际","命中","强度","若按阈值"], oc_rows) if oc_rows else '<div class="sub">暂无记录</div>'}
<div class="sub">累计 {len(outcomes)} 条，总命中 {hit_all}/{len(outcomes) if outcomes else 0}；强信号 {hit_s}/{len(strong)}</div>

<h2>交易记录</h2>
<div class="log">{chr(10).join(trades) if trades else '暂无交易'}</div>

<div class="sub" style="margin-top:28px">回测结论：v1 六架天平未通过单调性检验（ρ=−0.20, p=0.77），判定无效，仅作对照组。</div>
</body></html>"""
    p = OUT / "dashboard.html"
    p.write_text(html, encoding="utf-8")
    print("written", p)
    return p


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    build()