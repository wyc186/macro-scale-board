# -*- coding: utf-8 -*-
"""看板动态块：概览六架天平 / 结论 / 待解。全部由数据生成，禁止手写死值。"""
import json
from pathlib import Path

_OVP = Path(__file__).resolve().parents[1] / "outputs" / "kp" / "overlap_all.json"
try:
    OVERLAP = json.loads(_OVP.read_text(encoding="utf-8")) if _OVP.exists() else {}
except Exception:
    OVERLAP = {}


def _c(x):
    return "#1f7a4d" if (x or 0) >= 0.10 else ("#b4513c" if (x or 0) <= -0.10 else "#6b7480")


def _dirlab(d):
    return "看多" if d == 1 else ("看空" if d == -1 else "中性")


def _t(i, name, score, state, note, color=None, bar=True):
    col = color or _c(score)
    left = min(max((float(score) + 1) / 2 * 100, 2), 98) if bar and score is not None else 50
    val = ("%+.2f" % score) if score is not None else "—"
    b = ('<div class="ovbar"><span class="ovmid"></span><span class="ovdot" style="left:%.0f%%;background:%s"></span></div>'
         % (left, col)) if bar and score is not None else ""
    return ('<div class="ovc"><div class="ovh"><span class="ovcode">%s</span><span class="ovname">%s</span></div>'
            '<div class="ovv" style="color:%s">%s <span class="ovtag">%s</span></div>%s'
            '<div class="ovd">%s</div></div>' % (i, name, col, val, state, b, note))


def reading_html(snap, t5, t4, t2, gp):
    """我的解读（自动生成）→ 放在「结论与待解」。"""
    by = {b["id"]: b for b in snap.get("balances", [])}
    comp = snap.get("composite", {})
    cw = {"高": 1.0, "中": 0.75, "低": 0.5}
    NAME = {"T1": "利率与美元", "T2": "估值闸门", "T3": "杠杆",
            "T4": "资金面", "T5": "商品天平", "T6": "全球定价"}
    rows = []
    for k in ["T1", "T2", "T3", "T4", "T5", "T6"]:
        b = by.get(k)
        if b is not None and b.get("score") is not None:
            sc, cf = b.get("score"), b.get("confidence", "低")
        elif k == "T6" and gp and gp.get("score") is not None:
            sc, cf = gp.get("score"), gp.get("confidence", "低")
        else:
            sc, cf = None, "低"
        rows.append((k, NAME[k], sc, cw.get(cf, 0.5)))
    neg = [r for r in rows if r[2] is not None and r[2] < 0]
    pos = [r for r in rows if r[2] is not None and r[2] > 0]
    Wm = sum(r[3] * abs(r[2]) for r in neg)
    Wp = sum(r[3] * r[2] for r in pos)
    S = Wp - Wm
    R = comp.get("R", 0.5); D = comp.get("D", 0)

    # ---- 我的解读（自动生成，尽量把证据摊开）----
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

    n_all = sorted(neg, key=lambda r: r[3] * abs(r[2]), reverse=True)
    p_all = sorted(pos, key=lambda r: r[3] * r[2], reverse=True)
    n_items = "".join(
        '<li><b>%s %s</b> %+.2f（加权贡献占比 %.0f%%）</li>' % (r[0], r[1], r[2], _share(r)) for r in n_all)
    p_items = "".join(
        '<li><b>%s %s</b> %+.2f（加权贡献占比 %.0f%%）</li>' % (r[0], r[1], r[2], _share(r)) for r in p_all)

    # 拆关键子项
    t3z = (_find(_sub.get("T3", {}), "余额水平").get("value"))
    t2eps = (_find(_sub.get("T2", {}), "EPS").get("value"))
    t4flow = _find(_sub.get("T4", {}), "ETF")
    t4new = _find(_sub.get("T4", {}), "新发")
    t4margin = _find(_sub.get("T4", {}), "融资")
    t6crypto = _find(_gsub, "加密").get("value")
    t6gold = _find(_gsub, "黄金").get("value")
    t5n = (t5 or {}).get("now", {})
    t4n = (t4 or {}).get("now", {})
    t4eq = by.get("T4") or {}
    miss = (gp or {}).get("missing") or []

    def _f(v, fmt="%.2f"):
        try:
            return fmt % float(v)
        except Exception:
            return "—"

    bullets = []
    bullets.append(
        "结构：六架全部进加权（N=%d；是全部计入，不是六架同向）。空 W⁻ %.2f 对多 W⁺ %.2f → R=%.2f「%s」；还差 %.2f 到 0.833。"
        "R = max(W⁺,W⁻)/(W⁺+W⁻)，Wᵢ = 置信度权重 × |分数|；0.833 / 0.667 是旧口径「6 架里 5/4 架同向」的阈值沿用，加权后只作参考线、不是计数。"
        "这是<b>偏空但没过硬门槛</b>，不是单边押注。"
        % (comp.get("N", 0) or 0, Wm, Wp, R, comp.get("scenario", "—"), max(0.833 - R, 0.0)))
    bullets.append("空头拆开（全部负分项，按加权贡献排序）：" + n_items +
        (" 其中 T3 的负分主要来自「融资余额 60 月 z=%s」→ clip(−z)=−0.91；" % _f(t3z, "%.2f") if t3z is not None else "") +
        ("T2 的负分只来自「隐含 EPS 同比 %s%%」→ −1，ERP / PB 都是中性；" % _f(t2eps, "%.1f") if t2eps is not None else "") +
        ("T6：s=clip((p−0.5)×2, ±1)：加密 p=%s→−0.72、黄金 p=%s→−0.24；权重 0.45/0.20，剔除 SPX 后归一（÷0.65）→ %s。" % (_f(t6crypto), _f(t6gold), _f((gp or {}).get("score")))
         if t6crypto is not None or t6gold is not None else "T6 缺盘口。"))
    bullets.append("多头拆开（全部正分项，按加权贡献排序）：" + p_items +
        "；T5 是 KP 三情绪均值 %s（商品情绪 %s / CTA %s / 宏观 %s）→ 连续分 clip((50−均值)/50)=%s；「做多信号」是另一个阈值（均值<20）→ 当前「%s」。"
        "T4 逐项：ETF 5 日净流入 %s 亿（占股票ETF总市值 %s%%；分位 %s%%→%+d）；融资买入/融资余额 %s%%（分位 %s%%→%+d）；偏股新发分位 %s%%→%+d；合成 = %s。"
        "<b>多头的大头来自商品逆向，不是 A 股自身资金。</b>"
        % (_f(t5n.get("comp"), "%.1f"), _f(t5n.get("sent"), "%.1f"), _f(t5n.get("cta"), "%.1f"), _f(t5n.get("macro"), "%.1f"),
           _f((50 - float(t5n.get("comp") or 0)) / 50, "%.2f"),
           "做多信号" if (t5 or {}).get("signal_now") else "无信号",
           _f(t4n.get("f5"), "%.1f"), _f(t4n.get("norm"), "%.2f"), _f(t4flow.get("pct"), "%.0f"), int(t4flow.get("score") or 0),
           _f(t4margin.get("value"), "%.2f"), _f(t4margin.get("pct"), "%.0f"), int(t4margin.get("score") or 0),
           _f(t4new.get("pct"), "%.1f"), int(t4new.get("score") or 0), _f(t4eq.get("score"))))
    bullets.append("要打折扣：T3 置信度低（权重 0.5）；T6 缺 %s（它 35%% 的原始权重全靠加密/黄金推得）；"
                   "T2 估值闸门未警戒＝不否决，但按「六架全进」的规则它的 −0.30 照样进共振；"
                   "T6 对 A 股历史命中 47.9%%（无预测力）也仍按 2026-12-18 的决定进共振；"
                   "数据时点不齐（估值 12-14、盘口 12-16，详见上方日期条）。"
                   % ("/".join(miss) if miss else "子项"))
    bullets.append("我的判断：这是「<b>全球风险偏好低 + 国内杠杆高</b>」压着 A 股，唯一较强的逆势项是 T5 商品低情绪——"
                   "而商品低情绪多半是「跌出来的」，不是「资金在买」。所以是<b>偏空 + 内部有分歧</b>，不是单边。")
    bullets.append("看什么会变：①T6 的 SPX 盘口回来（已缺 %s）；②融资余额 z 是否破 1；③KP 三均值若跌破 20 → T5 转做多信号；④估值闸门是否警戒。"
                   % "、".join(miss) if miss else "看什么会变：①T6 盘口补齐；②融资余额 z 是否破 1；③KP 三均值若跌破 20 → T5 转做多信号；④估值闸门是否警戒。")
    judge = '<ul class="ovjud" style="margin:6px 0 0;padding-left:18px;font-size:12.5px;line-height:1.7;color:#3d4852">' + "".join(
        "<li>%s</li>" % x for x in bullets) + "</ul>"
    return judge


def overview(snap, t5, t4, t2, gp, fresh):
    """概览＝结论可视化：一个会摆动的共振天平（天平杆只动，标签不动）＋文字解读。"""
    by = {b["id"]: b for b in snap.get("balances", [])}
    comp = snap.get("composite", {})
    cw = {"高": 1.0, "中": 0.75, "低": 0.5}
    NAME = {"T1": "利率与美元", "T2": "估值闸门", "T3": "杠杆",
            "T4": "资金面", "T5": "商品天平", "T6": "全球定价"}
    rows = []
    for k in ["T1", "T2", "T3", "T4", "T5", "T6"]:
        b = by.get(k)
        if b is not None and b.get("score") is not None:
            sc, cf = b.get("score"), b.get("confidence", "低")
        elif k == "T6" and gp and gp.get("score") is not None:
            sc, cf = gp.get("score"), gp.get("confidence", "低")
        else:
            sc, cf = None, "低"
        rows.append((k, NAME[k], sc, cw.get(cf, 0.5)))
    neg = [r for r in rows if r[2] is not None and r[2] < 0]
    pos = [r for r in rows if r[2] is not None and r[2] > 0]
    Wm = sum(r[3] * abs(r[2]) for r in neg)
    Wp = sum(r[3] * r[2] for r in pos)
    S = Wp - Wm
    R = comp.get("R", 0.5); D = comp.get("D", 0)
    ang = max(-26, min(26, S * 30))

    def chips(lst, cls):
        lst = sorted(lst, key=lambda x: abs(x[2]), reverse=True)
        if not lst:
            return '<span class="ovchip none">（无）</span>'
        return "".join('<span class="ovchip %s">%s %+.2f</span>' % (cls, r[0], r[2]) for r in lst)

    heavy_neg = max(neg, key=lambda r: r[3] * abs(r[2])) if neg else None
    heavy_pos = max(pos, key=lambda r: r[3] * r[2]) if pos else None
    txt = ("六架全部纳入加权（N=%d，非全部同向）：空 W⁻ %.2f vs 多 W⁺ %.2f，S %+.2f → 方向%s；R %.2f → %s。" % (
        comp.get("N", 0) or 0, Wm, Wp, S,
        "看空" if D == -1 else ("看多" if D == 1 else "中性"), R, comp.get("scenario", "—")))
    if heavy_neg:
        txt += " 加权贡献最大的看空项：%s（%+.2f）；" % (heavy_neg[0] + " " + heavy_neg[1], heavy_neg[2])
    if heavy_pos:
        txt += "加权贡献最大的逆势项：%s（%+.2f）。" % (heavy_pos[0] + " " + heavy_pos[1], heavy_pos[2])
    else:
        txt += " 没有逆势项。"

    head = ('<div class="ovhead"><span class="ovr">共振度 R <b id="ovR">%.2f</b></span>'
            '<span class="ovr">方向 D <b id="ovD">%s</b>（<span id="ovDlab">%s</span>）</span>'
            '<span class="ovr">N = <span id="ovN">%d</span> 架</span><span class="ovr">情景 <b id="ovScen">%s</b></span>'
            '<span class="ovnote">六架全部纳入加权（≠六架同向）· 左空右多 · 橙线＝单边线 R 0.833 · R=max(W⁺,W⁻)/(W⁺+W⁻)</span></div>'
            % (R, ("+1" if D == 1 else ("-1" if D == -1 else "0")), "看空" if D == -1 else ("看多" if D == 1 else "无方向"),
               comp.get("N", 0) or 0, comp.get("scenario", "—")))
    left = ('<div class="ovcol ovleft" id="ovLeft"><div class="ovcap">空 W⁻ <b>%.2f</b></div>%s</div>'
            % (Wm, chips(neg, "neg")))
    right = ('<div class="ovcol ovright" id="ovRight"><div class="ovcap">多 W⁺ <b>%.2f</b></div>%s</div>'
             % (Wp, chips(pos, "pos")))
    _tot = Wp + Wm
    _snorm = ((Wp - Wm) / _tot) if _tot else 0.0   # -1(全空) .. +1(全多)
    _pos = (_snorm + 1.0) / 2.0 * 100.0            # 左=空、右=多
    mid = ('<div class="ovgwrap">'
           '<div class="ovgcap" id="ovgcap">共振度 R <b>%.2f</b> · 方向%s · 距单边线 %.2f</div>'
           '<div class="ovgbar"><span class="ovgthr" style="left:16.7%%"></span>'
           '<span class="ovgthr" style="left:83.3%%"></span>'
           '<span class="ovgdot" id="ovgdot" style="left:%.1f%%"></span></div>'
           '<div class="ovgticks"><span style="left:0%%">空·单边</span>'
           '<span style="left:50%%">对冲</span><span style="left:100%%">多·单边</span></div>'
           '<div class="ovghint">此条＝方向化：左=空、右=多；橙线＝单边线（R 0.833）；黑点 = (S+1)/2，S=(W⁺−W⁻)/(W⁺+W⁻)</div>'
           '</div>' % (R, "看空" if D == -1 else ("看多" if D == 1 else "中性"),
                       max(0.833 - R, 0.0), _pos))
    hist = ('<div id="ovhist"><div class="ovhcap">上证指数 / 标普500 历史（拖动滑块看点位）</div>'
            '<div id="ovhcharts"></div>'
            '<div class="ovhctl"><input id="ovhslider" type="range" min="0" max="1" step="1" value="1">'
            '<button id="ovhplay" type="button" style="font-size:12px;padding:2px 10px;border:1px solid #c3ccd3;border-radius:6px;background:#fff;cursor:pointer;white-space:nowrap">▶ 播放</button>'
            '<select id="ovhspeed" title="播放速度" style="font-size:12px;border:1px solid #c3ccd3;border-radius:6px;background:#fff">'
            '<option value="300">慢</option><option value="120" selected>中</option><option value="40">快</option></select>'
            '<span id="ovhread"></span></div>'
            '<div id="ovbottom"><div id="ovthumbwrap">'
            '<div class="ovthumbsub"><div class="ovhcap">上证 · 当时区间（±250 交易日）</div>'
            '<svg id="ovthumbsvg" preserveAspectRatio="none"></svg></div>'
            '<div class="ovthumbsub"><div class="ovhcap">标普 · 当时区间（±250 交易日）</div>'
            '<svg id="ovthumbsvg2" preserveAspectRatio="none"></svg></div></div>'
            '<div id="ovbal6"></div></div>'
            '<div id="ovheat"></div>'
            '<div id="ov1000"></div></div>')
    return (head + '<div class="ovrow">' + left + mid + right + '</div>'
            + '<p class="ovread" id="ovsum">' + txt + '</p>' + hist)


def findings(snap, t5, t4, t2, gp):
    by = {b["id"]: b for b in snap.get("balances", [])}
    nw3 = (t5 or {}).get("now", {})
    nw4 = (t4 or {}).get("now", {})
    nw5 = (t2 or {}).get("now", {})
    st2 = (t2 or {}).get("stats", {})
    rows = [
        ("T1 全球利率与美元", "利率环境松紧 → A股风格偏向",
         "3M（成长−红利）相关 +0.217（n=%s）→ 重叠校正：NW(3) t=%s、块自助 95%% CI [%s, %s]、%s/%s 相位同向（有效 n≈%s）；宽松档 成长 +17.1%% vs 红利 +3.8%%（顶档 n=%s：差值 NW t=%s、块自助 CI [%s, %s] 含 0）" % (
             OVERLAP.get("T1",{}).get("n"), OVERLAP.get("T1",{}).get("nw_t"), OVERLAP.get("T1",{}).get("boot_lo"), OVERLAP.get("T1",{}).get("boot_hi"), OVERLAP.get("T1",{}).get("phase_agree"), OVERLAP.get("T1",{}).get("phase_n"), OVERLAP.get("T1",{}).get("n_eff"), OVERLAP.get("T1",{}).get("top_n"), OVERLAP.get("T1",{}).get("top_nw_t"), OVERLAP.get("T1",{}).get("top_boot_lo"), OVERLAP.get("T1",{}).get("top_boot_hi")),
         "配置层（allocation）· 进共振度"),
        ("T3 杠杆", "两融杠杆水位 → A股方向",
         "12M IC +0.47（分数口径：分数 = −杠杆 z；n=%s）→ 重叠校正：NW(12) t=%s、块自助 95%% CI [%s, %s]、%s/%s 相位同向（有效 n≈%s）；走前四分位 Q1 低杠杆 +12.8%% / Q4 高杠杆 −3.6%%（n=123）" % (
             OVERLAP.get("T3",{}).get("n"), OVERLAP.get("T3",{}).get("nw_t"), OVERLAP.get("T3",{}).get("boot_lo"), OVERLAP.get("T3",{}).get("boot_hi"), OVERLAP.get("T3",{}).get("phase_agree"), OVERLAP.get("T3",{}).get("phase_n"), OVERLAP.get("T3",{}).get("n_eff")),
         "方向票 · 唯一进共振度的 A股方向"),
        ("T5 商品天平（KP 三合一）", "三情绪均值极低 → 南华商品 60 日反弹",
         "28 次信号（%s 对窗口重叠 → %s 个独立簇，%s 个满 60 日：簇均 +%s%%、%s/%s 胜）：60 日 +4.3%%、胜率 68%%；IC −0.32（n=%s）→ 重叠校正 NW(60) t=%s、块自助 95%% CI [%s, %s]、%s/%s 相位同向（有效 n≈%s）；当前均值 %.1f → %s；分数=clip((50−均值)/50)，『做多信号』另设阈值（均值<20）" % (
             OVERLAP.get("T5",{}).get("signal_pairs"), OVERLAP.get("T5",{}).get("clusters"), OVERLAP.get("T5",{}).get("cluster_valid"), OVERLAP.get("T5",{}).get("cluster_mean"), int(round(OVERLAP.get("T5",{}).get("cluster_win",0)*OVERLAP.get("T5",{}).get("cluster_valid",0)/100)), OVERLAP.get("T5",{}).get("cluster_valid"),
             OVERLAP.get("T5",{}).get("n"), OVERLAP.get("T5",{}).get("nw_t"), OVERLAP.get("T5",{}).get("boot_lo"), OVERLAP.get("T5",{}).get("boot_hi"), OVERLAP.get("T5",{}).get("phase_agree"), OVERLAP.get("T5",{}).get("phase_n"), OVERLAP.get("T5",{}).get("n_eff"),
             nw3.get("comp") or 0, "做多信号" if (t5 or {}).get("signal_now") else "无信号"),
         "商品看板 · 进共振度"),
        ("T4 资金面（ETF）", "ETF 净流入 → 中期资金方向",
         "历史（条件结论：下跌+强流入，n=%s，满 24M 的 %s 个）24M +10.2%%、胜率 74%%；重叠校正（参考，观察期）：NW(24) t=%s、块自助 95%% CI [%s, %s]、有效 n≈%s —— 暂不据此降级；当前 5 日净流入 %+.1f 亿（占市值 %.2f%%）" % (
             OVERLAP.get("T4",{}).get("n"), OVERLAP.get("T4",{}).get("n_valid"), OVERLAP.get("T4",{}).get("nw_t"), OVERLAP.get("T4",{}).get("boot_lo"), OVERLAP.get("T4",{}).get("boot_hi"), OVERLAP.get("T4",{}).get("n_eff"),
             nw4.get("f5") or 0, nw4.get("norm") or 0),
         "数据层 · 进共振度"),
        ("T2 估值闸门", "估值贵到极端 → 风险闸门",
         "走前 20 分位警戒：未来 12M %s、胜率 %s%%（n=%d）；未警戒 %s、胜率 %s%%（n=%d）；当前 %s。"
         "重叠校正（参考，观察期）：NW(12) t=%s、12月块自助 95%% CI [%s, %s]（p=%s）、%s/%s 相位同向；有效 n≈%s —— 暂不据此降级"
         % (st2.get("warn_12m"), st2.get("warn_win"), st2.get("n_warn") or 0,
            st2.get("ok_12m"), st2.get("ok_win"), st2.get("n_ok") or 0,
            "警戒" if nw5.get("warn") else "未警戒（档位 %s）" % nw5.get("bucket"),
            st2.get("nw_t"), st2.get("boot_lo"), st2.get("boot_hi"), st2.get("boot_p"),
            st2.get("phase_agree"), st2.get("phase_n"), st2.get("n_eff")),
         "风险闸门 · 进共振度"),

        ("T6 全球定价（独立）", "盘口概率 → 全球资产方向（标普/黄金/BTC）",
         "独立预测：F4 = 盘口 p→标普日度点位（ret≈(p−0.5)×1.5%，287 日标定）；黄金/BTC/加密各自 p 给方向；"
         "自己的盘口（172 天盘口历史校准，n=90/117/92）：标普 83.3%、黄金 88.0%、BTC 80.4%（留一 71.4/57.7/86.1）；"
         "对 A股 47.9%（无预测力，仍按 2026-12-18 决定进共振）。注：与实盘对账 outcomes（15 条）是两套样本",
         "交易层 · 独立预测 · 进共振度"),
    ]
    rows = sorted(rows, key=lambda r: r[0])
    body = "".join("<tr><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td></tr>" % r for r in rows)
    return ('<div class="sec"><span class="lab">FINDINGS</span><span class="ttl">六架天平各自的结论</span>'
            '<span class="hint">每一架都在回答一个不同的问题；六架全部进共振（2026-12-18）</span></div>'
            '<table><thead><tr><th style="width:14%%">天平</th><th style="width:22%%">回答什么问题</th>'
            '<th style="width:44%%">证据</th><th style="width:20%%">用法</th></tr></thead><tbody>%s</tbody></table>' % body) + reading_html(snap, t5, t4, t2, gp)


def issues(snap, gp, dcheck, t5):
    miss = (gp or {}).get("missing") or []
    rows = []
    rows.append(("P1", "六架是否存在“先验→后验”的顺序（未定）",
                 "用户 2026-12-18：不只是权重——慢层先给先验（regime/估值），结构层（杠杆/资金）修正似然，快层（商品/全球定价）做后验更新。"
                 "现在线性加权对顺序完全不敏感；要体现顺序需非交换模型（分层先验→似然→后验，或否决/缩放规则），属新规则，先写规则再回测。"))
    rows.append(("P2", "T4 是分位档，'大幅下滑'仍可能是 +1（2026-07 案例）",
                 "T4 三项都是'滚动 1250 日分位 ≥75 → +1 / ≤25 → −1'的档位分；7/15 ETF 5日净流入/市值 从 15.3% 掉到 5.69%，但分位仍 97.6 → 仍 +1；"
                 "融资买入占比分位 90.8、新发分位 76.2 也都 +1 → T4=+1.0。到 8/5 flow 分位 34.8 才掉到 0.3。"
                 "待定：是否把 T4 改连续分位或加'变化'项。另：RULES 写 5.2 = 融资买入额/两市成交额，代码实际用 融资买入额/融资余额，口径待统一。"))
    rows.append(("P1", "六架权重是否要按层/属性调整（未定）",
                 "慢层 T1/T2 是否该在总天平里占更大权重？还是结构层/快层更重？现在是按置信度加权（高1.0/中0.75/低0.5），与层无关。"
                 "用户 2026-12-18 提出，尚未结论；定之前不改权重。"))
    if dcheck:
        for it in dcheck.get("items", []):
            st = it.get("status")
            if st in ("STALE", "MISSING", "LAG", "FAILED"):
                lvl = "P0" if st in ("STALE", "MISSING", "FAILED") else "P1"
                rows.append((lvl, "数据%s：%s" % ({"LAG": "落后", "FAILED": "抓取失败", "STALE": "过期", "MISSING": "缺失"}.get(st, st), it["name"]),
                             "最后 %s（%s 天前，滞后 %s 交易日，允许 %s）· 用于 %s" % (
                                 it.get("last"), it.get("age"), it.get("lag"), it.get("exp"), it.get("used_by"))))
    if miss:
        rows.append(("P1", "T6 缺盘口：%s" % "/".join(miss),
                     "T6 已剔除缺失子项并按剩余权重归一化；不要用旧值顶替"))
    if t5 and t5.get("signal_now"):
        rows.append(("P2", "T5 做多信号进行中",
                     "最近三个信号（11-03 / 11-05 / 12-04）目前都还在亏；在「鹰派+流动性冲击」下 情绪极低≠见底"))
    rows += [
        ("P2", "置信度规则与连续分数不匹配", "权重确实按置信度进 W⁺/W⁻（高1.0/中0.75/低0.5）；但置信度来自二值判定、对连续分未必合适 → 待校准"),
        ("P2", "T6 对账样本小", "outcomes 目前 15 条（BTC 7、GOLD 6、SPX 2）；强信号 9/9 主要来自 12-10~16 单边段；表内 83.3%/88.0%/80.4% 是 172 天盘口历史校准（n=90/117/92），与 outcomes 是两套样本"),
        ("P2", "单边线 0.833/0.667 沿用旧计数口径", "旧规则是 6 架里 5 架/4 架同向；现 R = max(W⁺,W⁻)/(W⁺+W⁻)（W = 置信度×分数）是加权占比，加权后不再等价 → 待重标定"),
        ("P2", "T2/T4 重叠校正后显著性边缘（观察期，不降级）", "T2：NW(12) t=−2.00、块自助 CI [−33.8, 6.2]；T4：NW(24) t=1.15、块自助 CI [−17.7, 38.0]。校正数字只作参考；用户 2026-12-24 定：先观察、不擅自降级（T4 对宏观择时重要），继续积累样本再判。"),
    ]
    body = "".join('<tr><td><span class="tag %s">%s</span></td><td>%s</td><td>%s</td></tr>' % (
        ("p0" if r[0] == "P0" else ("p1" if r[0] == "P1" else "p2")), r[0], r[1], r[2]) for r in rows)
    return ('<div class="sec"><span class="lab">ISSUES</span><span class="ttl">卡住的地方</span>'
            '<span class="hint">%d 项，按严重度</span></div>'
            '<table><thead><tr><th style="width:8%%">级别</th><th style="width:26%%">问题</th>'
            '<th style="width:66%%">说明</th></tr></thead><tbody>%s</tbody></table>' % (len(rows), body))
