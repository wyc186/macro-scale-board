# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('board_blocks.py'); s = p.read_text(encoding='utf-8')
def rep(a, b, label):
    global s
    if a not in s:
        print('MISS:', label); return
    s = s.replace(a, b, 1); print('ok', label)

rep("""    n_top = sorted(neg, key=lambda r: r[3] * abs(r[2]), reverse=True)[:3]
    p_top = sorted(pos, key=lambda r: r[3] * r[2], reverse=True)[:2]
    n_items = "".join(
        '<li><b>%s %s</b> %+.2f（占总权重 %.0f%%）</li>' % (r[0], r[1], r[2], _share(r)) for r in n_top)
    p_items = "".join(
        '<li><b>%s %s</b> %+.2f（占总权重 %.0f%%）</li>' % (r[0], r[1], r[2], _share(r)) for r in p_top)""",
"""    n_all = sorted(neg, key=lambda r: r[3] * abs(r[2]), reverse=True)
    p_all = sorted(pos, key=lambda r: r[3] * r[2], reverse=True)
    n_items = "".join(
        '<li><b>%s %s</b> %+.2f（加权贡献占比 %.0f%%）</li>' % (r[0], r[1], r[2], _share(r)) for r in n_all)
    p_items = "".join(
        '<li><b>%s %s</b> %+.2f（加权贡献占比 %.0f%%）</li>' % (r[0], r[1], r[2], _share(r)) for r in p_all)""",
"items label")

rep("    t4new = _find(_sub.get(\"T4\", {}), \"新发\")",
    "    t4new = _find(_sub.get(\"T4\", {}), \"新发\")\n    t4margin = _find(_sub.get(\"T4\", {}), \"融资\")", "t4margin")

rep("    t5n = (t5 or {}).get(\"now\", {})",
    "    t5n = (t5 or {}).get(\"now\", {})\n    t4n = (t4 or {}).get(\"now\", {})\n    t4eq = by.get(\"T4\") or {}", "t4n")

rep("""    bullets.append(
        "结构：六架全在（N=%d）。空 W⁻ %.2f 对多 W⁺ %.2f → R=%.2f「%s」；单边线 0.833，还差 %.2f。"
        "这是<b>偏空但没过硬门槛</b>，不是单边押注。"
        % (comp.get("N", 0) or 0, Wm, Wp, R, comp.get("scenario", "—"), max(0.833 - R, 0.0)))""",
"""    bullets.append(
        "结构：六架全部进加权（N=%d；是全部计入，不是六架同向）。空 W⁻ %.2f 对多 W⁺ %.2f → R=%.2f「%s」；还差 %.2f 到 0.833。"
        "R = max(W⁺,W⁻)/(W⁺+W⁻)，Wᵢ = 置信度权重 × |分数|；0.833 / 0.667 是旧口径「6 架里 5/4 架同向」的阈值沿用，加权后只作参考线、不是计数。"
        "这是<b>偏空但没过硬门槛</b>，不是单边押注。"
        % (comp.get("N", 0) or 0, Wm, Wp, R, comp.get("scenario", "—"), max(0.833 - R, 0.0)))""",
"structure bullet")

rep("""    bullets.append("空头拆开：" + n_items +
        ("；其中 T3 的负分主要来自「融资余额 60 月 z=%s」→ −0.91；" % _f(t3z) if t3z is not None else "；") +
        ("T2 的负分只来自「隐含 EPS 同比 %s%%」→ −1，ERP / PB 都是中性；" % _f(t2eps, "%.1f") if t2eps is not None else "") +
        ("T6 的负分来自加密盘口 p=%s（黄金 p=%s）；SPX 缺 → 权重按 加密/黄金 归一。" % (_f(t6crypto), _f(t6gold))
         if t6crypto is not None or t6gold is not None else "T6 缺盘口。"))""",
"""    bullets.append("空头拆开（全部负分项，按加权贡献排序）：" + n_items +
        (" 其中 T3 的负分主要来自「融资余额 60 月 z=%s」→ clip(−z)=−0.91；" % _f(t3z, "%.2f") if t3z is not None else "") +
        ("T2 的负分只来自「隐含 EPS 同比 %s%%」→ −1，ERP / PB 都是中性；" % _f(t2eps, "%.1f") if t2eps is not None else "") +
        ("T6：s=clip((p−0.5)×2, ±1)：加密 p=%s→−0.72、黄金 p=%s→−0.24；权重 0.45/0.20，剔除 SPX 后归一（÷0.65）→ %s。" % (_f(t6crypto), _f(t6gold), _f((gp or {}).get("score")))
         if t6crypto is not None or t6gold is not None else "T6 缺盘口。"))""",
"short bullets")

rep("""    bullets.append("多头拆开：" + p_items +
        "；T5 是 KP 三情绪均值 %s（商品情绪 %s / CTA %s / 宏观 %s），信号「%s」；"
        "T4 是 ETF 5 日净流入 %s 亿（分位 %s%%），但偏股新发分位只有 %s%%。"
        "<b>多头的大头来自商品逆向，不是 A 股自身资金。</b>"
        % (_f(t5n.get("comp"), "%.1f"), _f(t5n.get("sent"), "%.1f"), _f(t5n.get("cta"), "%.1f"),
           _f(t5n.get("macro"), "%.1f"), "做多信号" if (t5 or {}).get("signal_now") else "无信号",
           _f(t4flow.get("value"), "%.1f"), _f(t4flow.get("pct"), "%.0f"), _f(t4new.get("pct"), "%.1f")))""",
"""    bullets.append("多头拆开（全部正分项，按加权贡献排序）：" + p_items +
        "；T5 是 KP 三情绪均值 %s（商品情绪 %s / CTA %s / 宏观 %s）→ 连续分 clip((50−均值)/50)=%s；「做多信号」是另一个阈值（均值<20）→ 当前「%s」。"
        "T4 逐项：ETF 5 日净流入 %s 亿（占股票ETF总市值 %s%%；分位 %s%%→%+d）；融资买入/融资余额 %s%%（分位 %s%%→%+d）；偏股新发分位 %s%%→%+d；合成 = %s。"
        "<b>多头的大头来自商品逆向，不是 A 股自身资金。</b>"
        % (_f(t5n.get("comp"), "%.1f"), _f(t5n.get("sent"), "%.1f"), _f(t5n.get("cta"), "%.1f"), _f(t5n.get("macro"), "%.1f"),
           _f((50 - float(t5n.get("comp") or 0)) / 50, "%.2f"),
           "做多信号" if (t5 or {}).get("signal_now") else "无信号",
           _f(t4n.get("f5"), "%.1f"), _f(t4n.get("norm"), "%.2f"), _f(t4flow.get("pct"), "%.0f"), int(t4flow.get("score") or 0),
           _f(t4margin.get("value"), "%.2f"), _f(t4margin.get("pct"), "%.0f"), int(t4margin.get("score") or 0),
           _f(t4new.get("pct"), "%.1f"), int(t4new.get("score") or 0), _f(t4eq.get("score"))))""",
"long bullets")

rep("""    bullets.append("要打折扣：T3 置信度低（权重只有 0.5）；T6 缺 %s（它 35%% 的原始权重全靠加密/黄金推得）；"
                   "T2 估值闸门未警戒 → 空头没有「估值贵」这条腿。"
                   % ("/".join(miss) if miss else "子项"))""",
"""    bullets.append("要打折扣：T3 置信度低（权重 0.5）；T6 缺 %s（它 35%% 的原始权重全靠加密/黄金推得）；"
                   "T2 估值闸门未警戒＝不否决，但按「六架全进」的规则它的 −0.30 照样进共振；"
                   "T6 对 A 股历史命中 47.9%%（无预测力）也仍按 2026-12-18 的决定进共振；"
                   "数据时点不齐（估值 12-14、盘口 12-16，详见上方日期条）。"
                   % ("/".join(miss) if miss else "子项"))""",
"discount bullet")
p.write_text(s, encoding='utf-8')
print('reading_html patched')
