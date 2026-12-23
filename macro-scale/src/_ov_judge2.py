# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('board_blocks.py'); s = p.read_text(encoding='utf-8')
a = s.index('    # ---- 我的分析（自动生成）----')
b = s.index('def findings(', a)
new = r'''    # ---- 我的解读（自动生成，尽量把证据摊开）----
    tot = Wp + Wm
    def _share(r):
        return (100.0 * r[3] * abs(r[2]) / tot) if tot else 0.0
    _sub = {}
    try:
        for b in snap.get("balances", []):
            _sub[b["id"]] = {x.get("name"): x for x in b.get("subs", [])}
    except Exception:
        pass
    _gsub = {}
    try:
        for x in (gp or {}).get("subs", []):
            _gsub[x.get("name", "")] = x
    except Exception:
        pass

    def _find(dd, key):
        for k, v in dd.items():
            if key in k:
                return v
        return {}

    n_top = sorted(neg, key=lambda r: r[3] * abs(r[2]), reverse=True)[:3]
    p_top = sorted(pos, key=lambda r: r[3] * r[2], reverse=True)[:2]
    n_items = "".join(
        '<li><b>%s %s</b> %+.2f（占总权重 %.0f%%）</li>' % (r[0], r[1], r[2], _share(r)) for r in n_top)
    p_items = "".join(
        '<li><b>%s %s</b> %+.2f（占总权重 %.0f%%）</li>' % (r[0], r[1], r[2], _share(r)) for r in p_top)

    # 拆关键子项
    t3z = (_find(_sub.get("T3", {}), "余额水平").get("value"))
    t2eps = (_find(_sub.get("T2", {}), "EPS").get("value"))
    t4flow = _find(_sub.get("T4", {}), "ETF")
    t4new = _find(_sub.get("T4", {}), "新发")
    t6crypto = _find(_gsub, "加密").get("value")
    t6gold = _find(_gsub, "黄金").get("value")
    t5n = (t5 or {}).get("now", {})
    miss = (gp or {}).get("missing") or []

    def _f(v, fmt="%.2f"):
        try:
            return fmt % float(v)
        except Exception:
            return "—"

    bullets = []
    bullets.append(
        "结构：六架全在（N=%d）。空 W⁻ %.2f 对多 W⁺ %.2f → R=%.2f「%s」；单边线 0.833，还差 %.2f。"
        "这是<b>偏空但没过硬门槛</b>，不是单边押注。"
        % (comp.get("N", 0) or 0, Wm, Wp, R, comp.get("scenario", "—"), max(0.833 - R, 0.0)))
    bullets.append("空头拆开：" + n_items +
        ("；其中 T3 的负分主要来自「融资余额 60 月 z=%s」→ −0.91；" % _f(t3z) if t3z is not None else "；") +
        ("T2 的负分只来自「隐含 EPS 同比 %s%%」→ −1，ERP / PB 都是中性；" % _f(t2eps, "%.1f") if t2eps is not None else "") +
        ("T6 的负分来自加密盘口 p=%s（黄金 p=%s）；SPX 缺 → 权重按 加密/黄金 归一。" % (_f(t6crypto), _f(t6gold))
         if t6crypto is not None or t6gold is not None else "T6 缺盘口。"))
    bullets.append("多头拆开：" + p_items +
        "；T5 是 KP 三情绪均值 %s（商品情绪 %s / CTA %s / 宏观 %s），信号「%s」；"
        "T4 是 ETF 5 日净流入 %s 亿（分位 %s%%），但偏股新发分位只有 %s%%。"
        "<b>多头的大头来自商品逆向，不是 A 股自身资金。</b>"
        % (_f(t5n.get("comp"), "%.1f"), _f(t5n.get("sent"), "%.1f"), _f(t5n.get("cta"), "%.1f"),
           _f(t5n.get("macro"), "%.1f"), "做多信号" if (t5 or {}).get("signal_now") else "无信号",
           _f(t4flow.get("value"), "%.1f"), _f(t4flow.get("pct"), "%.0f"), _f(t4new.get("pct"), "%.1f")))
    bullets.append("要打折扣：T3 置信度低（权重只有 0.5）；T6 缺 %s（它 35%% 的原始权重全靠加密/黄金推得）；"
                   "T2 估值闸门未警戒 → 空头没有「估值贵」这条腿。"
                   % ("/".join(miss) if miss else "子项"))
    bullets.append("我的判断：这是「<b>全球风险偏好低 + 国内杠杆高</b>」压着 A 股，唯一较强的逆势项是 T5 商品低情绪——"
                   "而商品低情绪多半是「跌出来的」，不是「资金在买」。所以是<b>偏空 + 内部有分歧</b>，不是单边。")
    bullets.append("看什么会变：①T6 的 SPX 盘口回来（已缺 %s）；②融资余额 z 是否破 1；③KP 三均值若跌破 20 → T5 转做多信号；④估值闸门是否警戒。"
                   % "、".join(miss) if miss else "看什么会变：①T6 盘口补齐；②融资余额 z 是否破 1；③KP 三均值若跌破 20 → T5 转做多信号；④估值闸门是否警戒。")
    judge = '<ul class="ovjud" style="margin:6px 0 0;padding-left:18px;font-size:12.5px;line-height:1.7;color:#3d4852">' + "".join(
        "<li>%s</li>" % x for x in bullets) + "</ul>"
    return (head + '<div class="ovrow">' + left + mid + right + '</div>'
            + '<p class="ovread">' + txt + '</p>' + judge)


'''
s = s[:a] + new + s[b:]
p.write_text(s, encoding='utf-8')
print('rich judgment written')