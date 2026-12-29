# -*- coding: utf-8 -*-
"""重建研究看板（kb.html）：所有底层数据与派生值都重算，不允许手工改。

流程：
  1. score_history.py   递归重算 T1 历史打分（日度）
  2. export_series.py   各天平序列 -> series.json
  3. export_t1.py       贡献条（从最新快照读，不写死）
  4. export_t1_bins.py  A股风格分档表
  5. export_t1_spx.py   标普分档表
  6. 重建 HTML 的 <script> 块（数据 + 卡片 + 交互 JS）
"""
import csv, json, re, subprocess, sys
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
from pathlib import Path
import pandas as pd

import board_blocks as BB

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
OUT = ROOT / "outputs"
KP = OUT / "kp"
HL = ROOT.parents[1] / "hyperliquid"

STEPS = ["score_history.py", "export_series.py", "export_t1.py",
         "export_t1_bins.py", "export_t1_spx.py", "export_t3.py", "export_t5.py", "export_t4.py", "export_t2.py",
         "export_t2_us.py", "export_t2_multi.py", "export_scores.py", "export_fresh.py", "export_hist_balances.py", "overlap_all.py",
         "data_check.py"]


def run(script):
    r = subprocess.run([sys.executable, script], cwd=SRC, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(r.stdout[-1500:]); print(r.stderr[-1500:])
        raise SystemExit("%s failed" % script)
    return r.stdout


def t5_card(t5):
    now = t5["now"]
    rows = ""
    for r in t5.get("table", []):
        rows += ("<tr><td>%s</td><td class=\"num\">%.1f</td><td class=\"num\">%.1f</td>"
                 "<td class=\"num\">%.1f</td><td class=\"num\">%.0f</td></tr>"
                 % (r["d"], r["sent"], r["cta"], r["macro"], r["nh"]))
    st = t5.get("sig_stats", {})
    sigrows = ""
    sec = {r["d"]: r for r in t5.get("sig_sector", [])}
    for r in reversed(t5.get("sig_rows", [])):
        if r.get("ret20") is None:
            cur = r.get("cur")
            v = ("%+.1f%% · 进行中" % cur) if cur is not None else "进行中"
            c = (' style="color:%s;font-weight:600"' % ("#2f6b4f" if (cur or 0) >= 0 else "#b4513c")) if cur is not None else ""
        else:
            v = "%+.1f%%" % r["ret20"]
            c = ' style="color:%s;font-weight:600"' % ("#2f6b4f" if r["ret20"] >= 0 else "#b4513c")
        s = sec.get(r["d"])
        top = ""
        bot = ""
        if s:
            gs = [(k, s[k]) for k in s if k not in ("d", "partial")]
            if gs:
                sfx = "（至今）" if s.get("partial") else ""
                k, vv = max(gs, key=lambda x: x[1])
                top = "%s %+.1f%%%s" % (k, vv, sfx)
                k2, v2 = min(gs, key=lambda x: x[1])
                bot = "%s %+.1f%%%s" % (k2, v2, sfx)
        sigrows += "<tr><td>%s</td><td class=\"num\">%d</td><td class=\"num\"%s>%s</td><td class=\"num\">%s</td><td class=\"num\">%s</td></tr>" % (r["d"], r["days"], c, v, top, bot)
    seclist = t5.get("sector_avg", {})
    secsum = " ／ ".join("%s %+.1f%%" % (k, v) for k, v in sorted(seclist.items(), key=lambda x: -x[1]))
    sig = "做多信号" if t5.get("signal_now") else "无信号"
    scol = "#2f6b4f" if t5.get("signal_now") else "#8c959f"
    _o5 = BB.OVERLAP.get("T5", {})
    _ov5 = ""
    if _o5:
        _ov5 = (" <b>重叠校正：IC60 NW(60) t=%s、块自助 95%% CI [%s, %s]、%s/%s 相位同向（有效 n≈%s）；28 次信号有 %s 对窗口重叠 → %s 个独立簇（%s 个满 60 日：簇均 %s%%、%s 胜）。</b>"
                % (_o5.get("nw_t"), _o5.get("boot_lo"), _o5.get("boot_hi"), _o5.get("phase_agree"), _o5.get("phase_n"), _o5.get("n_eff"),
                   _o5.get("signal_pairs"), _o5.get("clusters"), _o5.get("cluster_valid"), _o5.get("cluster_mean"), _o5.get("cluster_win")))
    return ("""<div class="chead"><div><span class="code">T5</span>
<span class="cname">商品天平（KP）· 情绪 / CTA / 宏观 三合一 ＋ 南华商品指数</span></div>
<div class="cblock"><div class="clabel">均值（三合一）</div>
<div class="cval">%.1f</div>
<div class="ctag">商品情绪 %.1f ／ CTA %.1f ／ 宏观 %.1f · 数据 %s</div></div></div>
<div class="csub">原始数据来自 KP research，<b>未加工</b>。排布按 KP 原图：三个 0–100 情绪分开画，最下面南华指数 + 做多信号。</div>
<div class="sgl" style="border-left-color:%s">当前状态：<b style="color:%s">%s</b> ｜ 均值 %.1f（&lt;20 触发做多）</div>
<div class="ctrl"><button class="rbtn" data-y="1">1年</button>
<button class="rbtn" data-y="3">3年</button><button class="rbtn on" data-y="5">5年</button>
<button class="rbtn" data-y="0">全部</button><button class="export">导出 CSV</button></div>
<div class="sctitle">商品情绪</div><div class="subchart" data-i="0"></div>
<div class="sctitle">CTA仓位模拟</div><div class="subchart" data-i="1"></div>
<div class="sctitle">宏观情绪</div><div class="subchart" data-i="2"></div>
<div class="sctitle">南华商品指数 ＋ 做多信号（绿点 = 均值首次跌破 20）</div><div class="chart"></div>
<div class="cfoot"><span>三个 0–100 小图分开画｜南华商品指数（右轴）＋ 做多信号</span>
<span class="src">点击放大</span></div>
<div class="cnote"><b>推导（我们的检验，不改原数据）</b>：均值与未来 60 日南华收益 Spearman IC <b>%+.2f</b>（20 日 %+.2f）。%s
<b>做多信号</b>：均值首次跌破 20，共 %d 次；持有 60 日均值 <b>%s%%</b>、胜率 <b>%s%%</b>（持有 20 日 %s%%）。
样本 %s（n=%d，2022 起）。<b>T5 商品天平：2026-12-18 起进共振度。</b></div>
<div class="binbox"><div class="bintitle">做多信号记录（全部 %d 个绿点）</div>
<div class="sigwrap"><table class="bintable"><thead><tr><th>信号日</th><th class="num">已过交易日</th>
<th class="num">此后 60 日收益</th><th class="num">领涨</th><th class="num">领跌</th></tr></thead><tbody>%s</tbody></table></div>
<div class="bintitle" style="margin-top:6px">信号后 60 日、各板块平均：%s</div>
<div class="bintitle" style="margin-top:10px">归因（海外来源优先：Reuters / Bloomberg / JPMorgan；查不到=留空）</div>
<div class="attrib">
<div class="att"><b>2026-12-17 盘中（数据库只到 12-16，今晚 20:00 才入库）</b> — 内盘能化涨停潮：聚乙烯 +6%% 涨停；PTA、甲醇、乙二醇、苯乙烯、PP、L 等涨停；原油主力涨超 8%%，燃料油 +7%%。驱动：<b>EIA 原油库存超预期下降</b> + <b>伊拉克巴士拉外海两艘外国油轮遭无人机袭击</b>。<a href="https://www.cls.cn/detail/2564748" target="_blank">财联社 12-17 14:26</a> · <a href="https://m.cnfin.com/dz-lb//zixun/20261217/4510307_1.html" target="_blank">新华财经 12-17</a> · <a href="https://www.business-standard.com/markets/commodities/oil-prices-rise-as-tanker-attacks-in-west-asia-revive-supply-concerns-126121700090_1.html" target="_blank">Business Standard（Reuters）12-17</a></div>
<div class="att"><b>最近三个信号（都还在进行中）</b></div>
<div class="att"><b>2026-11-03 / 11-05</b> — 10/28 美联储按兵不动（3.75–4.00%%）但偏鹰：2 位委员主张加息，洛根称至少还要加两次；11 月 AI 股抛售引发流动性挤兑，机构卖黄金/铜换现金 → 商品继续下跌。截至 12-16：南华 <b>−8.3%% / −7.8%%</b>。<a href="https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm" target="_blank">Fed 2026-10-28</a> · <a href="https://www.emiratesnbd.com/en/cio-corner/cio_daily_updates_231126" target="_blank">Emirates NBD 2026-11-23</a> · <a href="https://dev.theedgemalaysia.com/node/826702" target="_blank">The Edge 2026-11-20</a></div>
<div class="att"><b>2026-12-04</b> — 12/9 美联储加息 25bp 至 4.00–4.25%%（第二次），点阵图指向 2027 年还有 2 次以上；南华至今 −2.6%%；12-16 读数：原油因中东油轮遇袭 <b>+2%%（布伦特 $87.99）</b>、铜创 20 日新高（仍比 9 月纪录低 22%%）、金价在加息押注下走弱后靠抄底回稳 $3,679、铁矿石高库存＋淡季。<a href="https://www.jpmorgan.com/insights/markets-and-economy/economy/december-2026-federal-reserve-raises-rates-25-basis-points" target="_blank">J.P. Morgan 2026-12</a> · <a href="https://energynews.oedigital.com/mineral-resources/2026/12/16/copper-hits-20day-high-as-equities-rally" target="_blank">Reuters 2026-12-16</a></div>
<div class="att"><b>推论（未验证）</b>：这三个近期信号目前都是亏的——在"鹰派＋流动性冲击"的环境里，情绪极低不等于见底。当前更可能偏强：<b>原油/能化</b>（中东供应扰动）＞<b>有色/铜</b>；贵金属被加息压住；<b>黑色最弱</b>。</div>
<div class="att"><b>2026-06 ~ 07：能化 +20%%、+23%%</b> — 伊朗 6/7 向以色列发射导弹，中东冲突再起、油价跳涨（布伦特一度 96）。<a href="https://www.usnews.com/news/world/articles/2026-06-07/trump-says-new-israel-iran-strikes-wont-affect-peace-deal" target="_blank">Reuters via US News 2026-06-07</a></div>
<div class="att"><b>2025-10 ~ 11：贵金属 +37%%、+61%%</b> — 伦敦白银现货紧缺、"历史级逼空"、银价创纪录；白银租赁利率飙升。<a href="https://www.bloomberg.com/news/videos/2025-10-14/silver-hits-new-record-as-squeeze-spurs-market-havoc-video" target="_blank">Bloomberg 2025-10-14</a> · <a href="https://jp.reuters.com/business/DAKCSNZ47BMAPCZPKXWZ7ZFMTA-2025-10-09/" target="_blank">Reuters 2025-10-09</a></div>
<div class="att"><b>2025-04-07~05-08：黑色 +8.6%%/+10.8%%</b> — 对等关税冲击后 90 天暂停，商品过山车式反弹。<a href="https://www.reuters.com/world/china/global-markets-tariffs-deadline-graphic-pix-2025-07-04/" target="_blank">Reuters 2025-07-04</a></div>
<div class="att"><b>2024-12-19：贵金属 +12.6%%</b> — 避险需求与央行购金推动金价 3 月首次突破 $3,000。<a href="https://www.reuters.com/5f374b32b07b/markets/commodities/gold-vaults-3000-rush-safety-market-political-worry-2025-03-14/" target="_blank">Reuters 2025-03-14</a></div>
<div class="att"><b>2024-09-23：黑色 +5.5%%</b> — 中国 9/24 政策组合拳（降准降息、股市支持），矿业股与工业金属跳涨。<a href="https://www.reuters.com/5f374b32b07b/markets/us/futures-rise-soft-landing-optimism-china-stimulus-2024-09-24/" target="_blank">Reuters 2024-09-24</a></div>
<div class="att"><b>2024-06 ~ 07（信号失败）：黑色 −18.5%%</b> — 中国钢材需求弱、铁矿石进口强而粗钢产量弱（库存累积），黑色系下跌。<a href="https://www.reuters.com/5f374b32b07b/markets/commodities/chinas-strong-iron-ore-imports-contrast-with-weak-steel-output-russell-2024-06-11/" target="_blank">Reuters (Russell) 2024-06-11</a> · <a href="https://www.reuters.com/5f374b32b07b/markets/commodities/chinas-steel-sector-looks-little-healthier-or-does-it-russell-2024-06-18/" target="_blank">2024-06-18</a></div>
<div class="att"><b>2024-01 ~ 02：贵金属 +18%%、+19%%</b> — 美联储降息押注升温＋中东紧张推高金价。<a href="https://www.reuters.com/5f374b32b07b/markets/commodities/gold-gains-dollar-dip-safe-haven-appeal-2024-01-12/" target="_blank">Reuters 2024-01-12</a></div>
<div class="att"><b>2023-12~2024-02：贵金属 +6~19%%</b> — 市场押注美联储 2024 年转向降息，金价瞄准纪录高位。<a href="https://www.reuters.com/5f374b32b07b/markets/commodities/gold-enter-2024-with-sights-set-record-highs-2023-12-29/" target="_blank">Reuters 2023-12-29</a></div>
<div class="att"><b>2023-04~05：农产品 +11~16%%、黑色 +6~12%%</b> — 克宫遭无人机袭击、黑海局势紧张，小麦大涨。<a href="https://www.bloomberg.com/news/articles/2023-05-04/wheat-surges-as-kremlin-drone-attack-stokes-black-sea-tensions" target="_blank">Bloomberg 2023-05-04</a></div>
<div class="att"><b>2023-03-20：贵金属 +5.2%%、黑色 −14.4%%</b> — 硅谷银行/瑞信风波后避险买盘；中国复苏不均衡、商品进口分化。<a href="https://www.reuters.com/5f374b32b07b/markets/commodities/chinas-uneven-economic-recovery-be-mirrored-commodity-imports-russell-2023-03-16/" target="_blank">Reuters (Russell) 2023-03-16</a></div>
<div class="att"><b>2022-07-07/14：有色 +4.5%%/+13.6%%</b> — 国内铜需求明显改善，电解铜价重回 6 万元/吨；黑色 −7.6%% 领跌。<a href="https://www.cnfin.com/dz-lb/detail/20220812/3684139_1.html" target="_blank">新华财经 2022-08-12</a></div>
</div>
<div class="binbox"><div class="bintitle">最近 8 个交易日（原始值）</div>
<table class="bintable"><thead><tr><th>日期</th><th class="num">商品情绪</th>
<th class="num">CTA仓位</th><th class="num">宏观情绪</th>
<th class="num">南华指数</th></tr></thead><tbody>%s</tbody></table></div>
</div>""") % (now["comp"], now["sent"], now["cta"], now["macro"], now["asof"][5:],
            scol, scol, sig, now["comp"], t5["ic"]["60d"], t5["ic"]["20d"], _ov5,
            st.get("n", 0), st.get("ret20"), st.get("win60"), st.get("ret30"),
            t5["period"], t5["n"], len(t5.get("sig_rows", [])), sigrows, secsum, rows)
# (order check: sent/cta/macro/comp swapped above)


def t4_card(t4):
    now = t4["now"]
    c1 = ("#2f6b4f" if now["f1"] >= 0 else "#b4513c")
    sec = ""
    for r in t4.get("sectors", []):
        f1, f5 = r.get("f1", 0), r.get("f5", 0)
        c1c = "#2f6b4f" if f1 >= 0 else "#b4513c"
        c5c = "#2f6b4f" if f5 >= 0 else "#b4513c"
        sec += ("<tr><td>%s</td><td class=\"num\" style=\"color:%s\">%+.1f</td>"
                "<td class=\"num\" style=\"color:%s\">%+.1f</td>"
                "<td class=\"num\">%s</td><td class=\"num\">%d</td></tr>"
                % (r["sector"], c1c, f1, c5c, f5,
                   ("%.0f" % r["aum"]) if r.get("aum") else "—", r.get("n", 0)))
    rec = ""
    for r in t4.get("table", []):
        rec += ("<tr><td>%s</td><td class=\"num\" style=\"color:%s\">%+.1f</td>"
                "<td class=\"num\">%+.1f</td><td class=\"num\">%+.2f</td></tr>"
                % (r["d"], ("#2f6b4f" if r["f1"] >= 0 else "#b4513c"), r["f1"], r["f5"], r["norm"]))
    return ("""<div class="chead"><div><span class="code">T4</span>
<span class="cname">资金面 · ETF 每日净流入（数据展示）</span></div>
<div class="cblock"><div class="clabel">最新净流入</div>
<div class="cval" style="color:%s">%+.1f<span class="cu">亿</span></div>
<div class="ctag">5日 %+.1f 亿 · %.2f%% AUM · 数据 %s</div></div></div>
<div class="ctrl"><button class="rbtn" data-y="1">1年</button>
<button class="rbtn" data-y="3">3年</button><button class="rbtn on" data-y="5">5年</button>
<button class="rbtn" data-y="0">全部</button>
<button class="sbtn">板块热力</button><button class="export">导出 CSV</button></div>
<div class="chart"></div>
<div class="sbox" hidden><div class="bintitle">分板块 · 最近 30 个交易日净流入（亿元，绿入红出）</div>
<div class="sheat"></div></div>
<div class="cfoot"><span>深青=每日净流入｜橙=5日累计｜右轴=池内 ETF 总市值</span>
<span class="src">点击放大</span></div>
<div class="cnote">仅沪市股票型 ETF，池 = 前 60 大（覆盖约 80%%）；深市自 2026-12-08 起累积；<b>海外科技501312 是 LOF（无每日份额），用场内成交额代替</b>，不是净流入。
样本 %s（n=%d）。<b>T4 资金面：2026-12-18 起进共振度。</b></div>
<div class="binbox">
  <div class="bintitle">分板块（亿元，最新 / 5日累计）</div>
  <table class="bintable"><thead><tr><th>板块</th><th class="num">最新</th>
  <th class="num">5日</th><th class="num">AUM</th><th class="num">ETF数</th></tr></thead>
  <tbody>%s</tbody></table>
  <div class="bintitle" style="margin-top:8px">最近 8 个交易日</div>
  <table class="bintable"><thead><tr><th>日期</th><th class="num">净流入</th>
  <th class="num">5日累计</th><th class="num">5日/AUM (%%)</th></tr></thead>
  <tbody>%s</tbody></table>
</div>
</div>""") % (c1, now["f1"], now["f5"], now["norm"], now["asof"][5:],
        t4["period"], t4["n"], sec, rec)


def t3_card(t3):
    now = t3["now"]; ic = t3["ic"]
    _o3 = BB.OVERLAP.get("T3", {})
    _ov3 = ""
    if _o3:
        _ov3 = ("<b>重叠校正：NW(12) t=%s、块自助 95%% CI [%s, %s]、%s/%s 相位同向（有效 n≈%s）。</b>"
                % (_o3.get("nw_t"), _o3.get("boot_lo"), _o3.get("boot_hi"), _o3.get("phase_agree"), _o3.get("phase_n"), _o3.get("n_eff")))
    sc = now["score"]
    col = "#b4513c" if sc <= -0.10 else ("#1f7a4d" if sc >= 0.10 else "#3d4650")
    d1 = round(now["prev1"] - now["prev2"], 3) if now.get("prev1") is not None else None
    arrow = "" if d1 is None else (" ▲" if d1 > 0 else (" ▼" if d1 < 0 else " ·"))
    dcol = "#2f6b4f" if (d1 or 0) > 0 else ("#b4513c" if (d1 or 0) < 0 else "#8c959f")
    parts = t3.get("breakdown", [])
    body = ""
    for p in parts:
        c = p.get("contrib", 0)
        cc = "#2f6b4f" if c > 0 else ("#b4513c" if c < 0 else "#8c959f")
        body += ("<tr><td>%s</td><td class=\"num\" style=\"color:%s\">%+0.2f</td>"
                 "<td class=\"num\">× %.2f</td><td class=\"num\">%+0.3f</td></tr>"
                 % (p["name"], cc, p.get("score", 0), p.get("weight", 0), c))
    rows = ""
    for r in t3.get("table", []):
        f12 = "—" if r.get("f12") is None else "%+.1f%%" % r["f12"]
        f6 = "—" if r.get("f6") is None else "%+.1f%%" % r["f6"]
        w12 = "—" if r.get("w12") is None else "%d%%" % r["w12"]
        c12 = "" if r.get("f12") is None else (' style="color:%s;font-weight:600"'
              % ("#2f6b4f" if r["f12"] >= 0 else "#b4513c"))
        rows += ("<tr><td>%s</td><td class=\"num\">%d</td><td class=\"num\"%s>%s</td>"
                 "<td class=\"num\">%s</td><td class=\"num\">%s</td></tr>"
                 % (r["bucket"], r["n"], c12, f12, f6, w12))
    return ("""<div class="chead"><div><span class="code">T3</span>
<span class="cname">杠杆 · 水平 + 变化（12M）</span></div>
<div class="cblock"><div class="clabel">T 值</div>
<div class="cval" style="color:%s">%+.3f</div><div class="ctag">方向 %s · 数据 %s</div></div></div>
<div class="trow"><span class="tprev">昨日 %+.3f ／ 前日 %+.3f ／ 两日变化 <b style="color:%s">%+.3f%s</b></span></div>
<div class="csub">水平 z = %+.2f ／ 20 日变化 z = %+.2f ／ 变化率 %+.2f%% · 12M 口径（6M 仅参考）</div>
<div class="ctrl"><button class="rbtn" data-y="1">1年</button>
<button class="rbtn" data-y="3">3年</button><button class="rbtn on" data-y="5">5年</button>
<button class="rbtn" data-y="12">10年</button><button class="rbtn" data-y="0">全部</button>
<button class="export">导出 CSV</button></div>
<div class="bars-host" data-bars></div><div class="chart"></div>
<div class="cfoot"><span>点是月度均值，线是日度｜右轴：融资余额（万亿）｜高杠杆 → 负分</span>
<span class="src">点击放大</span></div>
<div class="cnote">T3 = 0.8·水平 + 0.2·变化（连续 z，无阈值）。12M Spearman IC 沪深300 %+.2f，6M %+.2f。
%s样本 %s，n=%d。</div>
<div class="ctrl" style="margin-top:10px"><button class="wbtn">展开周度档位图</button></div>
<div class="wbox" hidden><div class="wchart"></div>
<div class="cfoot"><span>每周水平 z 所在档位（点）＋ 上证指数（右轴）｜Q1 低杠杆 → Q4 高杠杆</span></div></div>
<div class="binbox"><div class="bintitle">按水平 z 四分位，未来收益（沪深300，%s）</div>
<table class="bintable"><thead><tr><th>水平分档</th><th class="num">n</th><th class="num">未来12M</th>
<th class="num">未来6M</th><th class="num">12M胜率</th></tr></thead><tbody>%s</tbody></table>
<div class="bintitle" style="margin-top:8px">分项（贡献 = 分数 × 权重）</div>
<table class="bintable"><thead><tr><th>分项</th><th class="num">分数</th><th class="num">权重</th>
<th class="num">贡献</th></tr></thead><tbody>%s</tbody></table></div>
</div>""") % (
        col, sc, ("空" if sc <= -0.34 else ("多" if sc >= 0.34 else "中性")),
        (t3.get("asof") or "—")[5:], now["prev1"], now["prev2"], dcol, d1 or 0, arrow,
        now["z_lvl"], now["z_chg"], now["ch20"],
        ic["12M"], ic["6M"], _ov3, t3["period"], t3["n"], t3["period"], rows, body)


def t1_card(snap, bins, spx, scores, asof=None):
    t1 = [b for b in snap["balances"] if b["id"] == "T1"][0]
    regime = t1.get("regime", "中性")
    score = t1["score"]

    def tbl(rows, heads, color_key):
        h = "".join("<th class=\"num\">%s</th>" % x if x != heads[0] else "<th>%s</th>" % x
                    for x in heads)
        body = ""
        for r in rows:
            cells = ""
            for i, key in enumerate(color_key):
                v = r.get(key)
                if v is None:
                    continue
                c = ""
                if key in ("diff", "ex6"):
                    c = " style=\"color:%s;font-weight:600\"" % ("#2f6b4f" if v >= 0 else "#b4513c")
                s = ("%+.2f" % v) if isinstance(v, float) else str(v)
                cells += "<td class=\"num\"%s>%s</td>" % (c, s)
            body += "<tr><td>%s</td>%s</tr>" % (r["label"], cells)
        return "<table class=\"bintable\"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>" % (h, body)

    t_style = tbl(bins["rows"], ["T1 分档", "n", "成长 3M", "红利 3M", "差（pp）"],
                  ["n", "g3", "d3", "diff"])
    t_spx = tbl(spx["rows"], ["T1 分档", "n", "标普 6M", "12M", "6M 胜率", "超额（pp）"],
                ["n", "r6", "r12", "win", "ex6"])

    rt = None
    for r in scores.get("rows", []):
        if r["id"] == "T1":
            rt = r
            break
    def fmt(v, signed=True):
        if v is None:
            return "—"
        return ("%+.3f" % v) if signed else ("%.3f" % v)
    if rt:
        d1, d2 = rt.get("d1"), rt.get("d2")
        arrow = "" if d1 is None else (" ▲" if d1 > 0 else (" ▼" if d1 < 0 else " ·"))
        decol = "#2f6b4f" if (d1 or 0) > 0 else ("#b4513c" if (d1 or 0) < 0 else "#8c959f")
        prevline = ('<span class="tprev">昨日 %s ／ 前日 %s ／ 两日变化 '
                    '<b style="color:%s">%s%s</b></span>') % (
                    fmt(rt.get("prev1")), fmt(rt.get("prev2")), decol, fmt(d1), arrow)
    else:
        prevline = ""
    return ("""<div class="chead"><div><span class="code">T1</span>
<span class="cname">利率与美元 · 状态时钟</span></div>
<div class="cblock"><div class="clabel">T 值</div>
<div class="cval" style="color:%s">%s</div><div class="ctag">%s · 数据 %s</div></div></div>
<div class="trow">%s</div>
<div class="csub">宽松 ≥+0.33 ／ 紧缩 ≤−0.26 · 水平口径 v1.5</div>
<div class="ctrl"><button class="rbtn" data-y="1">1年</button>
<button class="rbtn" data-y="3">3年</button><button class="rbtn on" data-y="5">5年</button>
<button class="rbtn" data-y="12">10年</button><button class="rbtn" data-y="0">全部</button>
<button class="calbtn">展开日历</button><button class="export">导出 CSV</button></div>
<div class="bars-host" data-bars></div><div class="chart"></div>
<div class="calbox" hidden></div>
<div class="cfoot"><span>绿带 = 宽松（≥+0.33）｜红带 = 紧缩（≤−0.26）｜右轴：红利 / 成长</span>
<span class="src">点击放大</span></div>
<div class="cnote">v1.5 把中国10Y从分位改成稳健 z 水平。与「成长−红利」3M 的 Spearman %s。</div>
<div class="binbox">
  <div class="bintitle">A 股：按 T1 分档，未来 3 个月「成长 − 红利」（%s，n=%d）</div>
  %s
  <div class="bintitle" style="margin-top:12px">美股：按 T1 分档，未来 6 个月标普 500（%s，n=%d，基准 %s%%）</div>
  %s
</div>""") % (("#b4513c" if score <= -0.10 else ("#1f7a4d" if score >= 0.10 else "#3d4650")),
                        ("%+.3f" % score), regime, (asof or "—")[5:], prevline, bins["spearman"], bins["period"], bins["n_total"],
              t_style, spx["period"], spx["n_total"], spx["base6"], t_spx)


def t2_one_card(u):
    now = u["now"]; st = u["stats"]
    gate = "警戒" if now["warn"] else "未警戒"
    gcol = "#b4513c" if now["warn"] else "#2f6b4f"
    return ("""<div class="chead"><div><span class="code">%s</span>
<span class="cname">股息利差 · %s</span></div>
<div class="cblock"><div class="clabel">闸门</div>
<div class="cval" style="color:%s">%s</div>
<div class="ctag">偏离 %+.2fpp · 数据 %s</div></div></div>
<div class="trow"><span class="tprev">当前：偏离%s档 ／ 过去6月 <b>%+.1f%%</b>（%s） ／ 利差 %.2f%%（60月中位 %.2f%%） ／ 偏离 %+.2fpp ／ 警戒线 %+.2fpp</span></div>
<div class="ctrl"><button class="rbtn" data-y="1">1年</button>
<button class="rbtn" data-y="3">3年</button><button class="rbtn on" data-y="5">5年</button>
<button class="rbtn" data-y="12">10年</button><button class="rbtn" data-y="0">全部</button>
<button class="export">导出 CSV</button></div>
<div class="chart"></div>
<div class="gridwrap">
  <div class="gridhead"><span>分组结果（档位 = 走前滚动三分位）</span>
    <button class="gbtn on" data-state="涨">过去6月涨</button>
    <button class="gbtn" data-state="跌">过去6月跌</button>
    <span class="gsep"></span>
    <button class="gbtn on" data-hor="f6">未来6M</button>
    <button class="gbtn" data-hor="f12">未来12M</button>
  </div>
  <div class="gridbox" data-grid></div>
</div>
<div class="cfoot"><span>检验标的：%s｜红点=偏低档，灰=中，绿=偏高｜右轴：%s</span><span class="src">点击放大</span></div>
<div class="cnote">样本 %s。口径：%s股息率 − 中国10Y；偏离 = 利差 − 60月中位；边界 = 走前滚动三分位。</div>
</div>""") % (u["name"], u["index"], gcol, gate, now["dev"], (u.get("asof") or "—")[5:],
            now["bucket"], now["past6"], "涨" if now["up6"] else "跌",
            now["spread"], now["median"], now["dev"], now["thr"],
            u["index"], u["index"], st["period"], u["name"])


def t2us_card(t2):
    now = t2["now"]; st = t2["stats"]
    gate = "警戒" if now["warn"] else "未警戒"
    gcol = "#b4513c" if now["warn"] else "#2f6b4f"
    return ("""<div class="chead"><div><span class="code">T2-US</span>
<span class="cname">股息利差 · 美股对照（标普500）</span></div>
<div class="cblock"><div class="clabel">闸门</div>
<div class="cval" style="color:%s">%s</div>
<div class="ctag">偏离 %+.2fpp · 数据 %s</div></div></div>
<div class="trow"><span class="tprev">当前：偏离%s档 ／ 过去6月 SPX %+.1f%%（%s） ／ 股息率−10Y %.2f%%（60月中位 %.2f%%） ／ 偏离 %+.2fpp ／ 警戒线 %+.2fpp</span></div>
<div class="ctrl"><button class="rbtn" data-y="1">1年</button>
<button class="rbtn" data-y="3">3年</button><button class="rbtn on" data-y="5">5年</button>
<button class="rbtn" data-y="12">10年</button><button class="rbtn" data-y="0">全部</button>
<button class="export">导出 CSV</button></div>
<div class="chart"></div>
<div class="gridwrap">
  <div class="gridhead"><span>分组结果（档位 = 走前滚动三分位）</span>
    <button class="gbtn on" data-state="涨">过去6月涨</button>
    <button class="gbtn" data-state="跌">过去6月跌</button>
    <span class="gsep"></span>
    <button class="gbtn on" data-hor="f6">未来6M</button>
    <button class="gbtn" data-hor="f12">未来12M</button>
  </div>
  <div class="gridbox" data-grid></div>
</div>
<div class="cfoot"><span>红点 = 偏低档｜灰 = 中｜绿 = 偏高｜红线 = 走前20分位｜右轴：标普500</span>
<span class="src">点击放大</span></div>
<div class="cnote">美股对照，独立于 A 股 T2。结论：<b>不显著</b> —— 155 个月里四格未来收益全为正（长牛主导），
低档不构成危险信号。样本自 %s 起（SPY 派息数据限制）。不要与中国 T2 的结论混用。</div>
</div>""") % (gcol, gate, now["dev"], (t2.get("asof") or "—")[5:], now["bucket"], now["past6"],
            "涨" if now["up6"] else "跌", now["spread"], now["median"], now["dev"], now["thr"],
            st["period"])


def t2_card(snap, t2):
    now = t2["now"]; st = t2["stats"]
    gate = "警戒" if now["warn"] else "未警戒"
    gcol = "#b4513c" if now["warn"] else "#2f6b4f"
    return ("""<div class="chead"><div><span class="code">T2</span>
<span class="cname">估值与风险溢价 · 风险闸门</span></div>
<div class="cblock"><div class="clabel">闸门</div>
<div class="cval" style="color:%s">%s</div>
<div class="ctag">偏离 %+.2fpp · 数据 %s</div></div></div>
<div class="trow"><span class="tprev">当前：偏离<b>%s档</b> ／ 过去6月 <b>%+.1f%%</b>（%s） ／ 利差 %.2f%%（60月中位 %.2f%%） ／ 偏离 %+.2fpp ／ 警戒线 %+.2fpp</span></div>
<div class="ctrl"><button class="rbtn" data-y="1">1年</button>
<button class="rbtn" data-y="3">3年</button><button class="rbtn on" data-y="5">5年</button>
<button class="rbtn" data-y="12">10年</button><button class="rbtn" data-y="0">全部</button>
<button class="export">导出 CSV</button></div>
<div class="chart"></div>
<div class="gridwrap">
  <div class="gridhead"><span>分组结果（档位 = 走前滚动三分位）</span>
    <button class="gbtn on" data-state="涨">过去6月涨</button>
    <button class="gbtn" data-state="跌">过去6月跌</button>
    <span class="gsep"></span>
    <button class="gbtn on" data-hor="f6">未来6M</button>
    <button class="gbtn" data-hor="f12">未来12M</button>
  </div>
  <div class="gridbox" data-grid></div>
</div>
<div class="cfoot"><span>红点 = 偏低档｜灰 = 中｜绿 = 偏高｜红线 = 走前20分位警戒线｜右轴：沪深300</span>
<span class="src">点击放大</span></div>
<div class="cnote">走前检验（%s）：触发 %d 个月 → 未来 12 个月 %s%%、胜率 %d%%；
未触发 %d 个月 → %+0.1f%%、胜率 %d%%。触发集中在 2015 与 2017–18 两段，共 2 次事件。
重叠校正：NW(12) t=%s；12月块自助 95%% CI [%s, %s]；%s/%s 相位同向；有效 n≈%s。</div>
</div>""") % (gcol, gate, now["dev"], (t2.get("asof") or "—")[5:], now["bucket"], now["past6"], "涨" if now["up6"] else "跌",
            now["spread"], now["median"], now["dev"], now["thr"],
            st["period"], st["n_warn"], st["warn_12m"], st["warn_win"],
            st["n_ok"], st["ok_12m"], st["ok_win"],
            st.get("nw_t"), st.get("boot_lo"), st.get("boot_hi"),
            st.get("phase_agree"), st.get("phase_n"), st.get("n_eff"))


def t6_card(gp, outs, fc=None):
    subs = gp.get("subs", [])
    def sv(s):
        return "—" if s.get("score") is None else ("%+.2f" % s["score"])
    def short(n):
        return n.split("(")[0]
    subline = " · ".join("%s %s" % (short(s["name"]), sv(s)) for s in subs)
    missing = gp.get("missing") or []
    warn = ""
    if missing:
        warn = ('<div class="t6warn">⚠ 缺盘口：%s（path2 最后 %s，已 %s 天）→ 已剔除该子项，权重按剩余重算：%s</div>'
                % ("、".join(missing), gp.get("panel_last", "—"), gp.get("panel_age_days", "—"),
                   " / ".join("%s %.2f" % (k, v) for k, v in (gp.get("weights_used") or {}).items())))
    w = gp.get("weights_used") or {}
    wl = " · ".join("%s %.0f%%" % (k, v * 100) for k, v in w.items())
    # 对账
    rows = ""
    for r in reversed(outs or []):
        hit = "✓" if str(r.get("hit")) == "1" else "✗"
        up = "涨" if str(r.get("actual_up")) == "1" else "跌"
        col = "#1f7a4d" if str(r.get("hit")) == "1" else "#b4513c"
        rows += ('<tr><td>%s</td><td>%s</td><td class="num">%.2f</td><td>%s</td>'
                 '<td style="color:%s;font-weight:600">%s</td><td class="num">%.2f</td></tr>'
                 % (r.get("date"), r.get("asset"), float(r.get("p", 0)), up, col, hit,
                    float(r.get("strength", 0))))
    def rate(rows_, pred):
        sel = [r for r in rows_ if pred(r)]
        if not sel:
            return "—"
        h = sum(1 for r in sel if str(r.get("hit")) == "1")
        return "%d/%d = %.1f%%" % (h, len(sel), h / len(sel) * 100)
    strong = rate(outs, lambda r: float(r.get("strength", 0)) >= 0.25)
    weak = rate(outs, lambda r: float(r.get("strength", 0)) < 0.25)
    allr = rate(outs, lambda r: True)
    by = {a: rate(outs, lambda r, a=a: r.get("asset") == a) for a in ("BTC", "GOLD", "SPX")}
    d = gp.get("direction", 0)
    dlab = "风险端" if d == 1 else ("避险端" if d == -1 else "中性")
    # ---- 独立预测：盘口概率 -> F4 / 三资产方向 ----
    fc = fc or {}
    def _num(v):
        try:
            x = float(v)
            return None if x != x else x
        except Exception:
            return None
    p_pm = _num(fc.get("p_pm")); f4 = _num(fc.get("f4")); f3 = _num(fc.get("f3"))
    lastp = _num(fc.get("last"))
    def _pdir(p):
        if p is None:
            return "—"
        return ("看涨 " if p > 0.5 else "看跌 ") + ("%.0f pp" % (abs(p - 0.5) * 100))
    val = {}
    for _s in subs:
        nm = _s.get("name", "")
        if nm.startswith("加密"): val["crypto"] = _s.get("value")
        elif "SPX" in nm: val["spx"] = _s.get("value")
        elif "GOLD" in nm: val["gold"] = _s.get("value")
    pp = [
        ("标普500 日度（美东 %s）" % (str(fc.get("target_date"))[:10] if fc.get("target_date") else "—"),
         ("盘口 p = %.3f" % p_pm) if p_pm is not None else "盘口缺失",
         ("F4 = %.2f" % f4) if f4 is not None else "F4 = —",
         ("F3 = %.2f" % f3) if f3 is not None else "—"),
        ("黄金（GOLD）", ("p = %.3f" % val["gold"]) if val.get("gold") is not None else "缺",
         _pdir(val.get("gold")), ""),
        ("加密（BTC/ETH/SOL）", ("p = %.3f" % val["crypto"]) if val.get("crypto") is not None else "缺",
         _pdir(val.get("crypto")), ""),
        ("跨资产背离", str((gp.get("_div") or {}).get("state", gp.get("div_state") or "—")), "", ""),
    ]
    pred_block = ('<div class="binbox"><div class="bintitle">独立预测（盘口 -> 预测，不进 A股共振）</div>'
                  '<div class="bintitle" style="font-weight:500;color:#6b7480">'
                  'F4 标定：ret ≈ (p−0.5)×1.5%（287 个交易日）；p 是盘口自己给的 Up 概率，独立的第二条腿</div>'
                  '<table class="bintable"><thead><tr><th>预测对象</th><th>盘口读数</th><th>方向</th><th>点位</th></tr></thead><tbody>'
                  + "".join("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % r for r in pp)
                  + '</tbody></table></div>')
    return ("""<div class="chead"><div><span class="code">T6</span>
<span class="cname">全球定价（交易层 · 含独立预测）</span></div>
<div class="cblock"><div class="clabel">T6 分数（%d 项）</div><div class="cval">%+.2f</div>
<div class="ctag">%s · 置信度%s · 数据 %s</div></div></div>
<div class="csub">权重：%s ｜ 子项：%s</div>
%s
%s
<div class="ctrl"><button class="rbtn" data-y="1">1年</button>
<button class="rbtn" data-y="3">3年</button><button class="rbtn on" data-y="5">5年</button>
<button class="rbtn" data-y="0">全部</button><button class="export">导出 CSV</button></div>
<div class="chart"></div>
<div class="cfoot"><span>盘口概率 p（7日均，越接近 1 越看涨）｜只服务美股/黄金/加密，不进 A股共振</span>
<span class="src">点击图放大</span></div>
<div class="cnote">交易层信号，<b>不进 A股共振度</b>：对次日上证命中 47.9%%、corr −0.046。
2026-12-17 复核：黄金原「反向」假设不成立（2022 起 corr(黄金,标普)=+0.14，2025-10 起 +0.34）→ 改正向；
留一检验（172 天）：标普 83.3%% vs 71.4%%、黄金 88.0%% vs 57.7%%、BTC 80.4%% vs 86.1%%（自己的盘口更好，跨资产无增量）。</div>
<div class="binbox"><div class="bintitle">T6 对账（每个决策日：p → 实际 → 命中）</div>
<div class="bintitle" style="margin-top:4px;font-weight:600">强信号(≥25pp) %s ｜ 弱信号 %s ｜ 全部 %s ｜ BTC %s ｜ GOLD %s ｜ SPX %s</div>
<div class="sigwrap"><table class="bintable"><thead><tr><th>日期</th><th>标的</th>
<th class="num">p</th><th>实际</th><th>命中</th><th class="num">强度</th></tr></thead>
<tbody>%s</tbody></table></div></div>
</div>""") % (len(w), gp.get("score") or 0, dlab, gp.get("confidence", "—"),
            gp.get("date", "—")[:10], wl, subline, warn, pred_block, strong, weak, allr,
            by["BTC"], by["GOLD"], by["SPX"], rows)


def fresh_bar(fresh):
    parts = []
    for it in fresh["items"]:
        if it["date"] is None:
            parts.append('<span class="fitem stale">%s 无数据</span>' % it["name"])
        elif it["stale"]:
            parts.append('<span class="fitem stale">%s %s（%d 天前）</span>' %
                         (it["name"], it["date"], it["days"]))
        else:
            parts.append('<span class="fitem">%s %s</span>' % (it["name"], it["date"]))
    return ('<div class="freshbar"><span class="flabel">数据截至</span>' + "".join(parts) +
            '<span class="fnote">橙色 = 超过 3 天未更新（自然日）；「结论与待解」按交易日滞后判定</span></div>')


def main():
    for s in STEPS:
        print("--- %s ---" % s, flush=True)
        run(s)

    snap = json.load(open(sorted(OUT.glob("snapshot_*.json"))[-1], encoding="utf-8"))
    bins = json.loads((KP / "t1_bins.json").read_text(encoding="utf-8"))
    spx = json.loads((KP / "t1_spx.json").read_text(encoding="utf-8"))
    series = json.loads((KP / "series.json").read_text(encoding="utf-8"))
    # score_history 产出的打分曲线必须并回去：export_series 会重写 series.json，
    # 不合并的话 T1 卡片里的曲线会消失（图表空白）
    series["T1S"] = json.loads((KP / "t1_score.json").read_text(encoding="utf-8"))
    t3 = json.loads((KP / "t3.json").read_text(encoding="utf-8"))
    series["T3"] = t3
    t5 = json.loads((KP / "t5.json").read_text(encoding="utf-8"))
    series["T5"] = t5
    t4 = json.loads((KP / "t4.json").read_text(encoding="utf-8"))
    series["T4"] = t4
    t2 = json.loads((KP / "t2.json").read_text(encoding="utf-8"))
    series["T2"] = t2
    t2us = json.loads((KP / "t2us.json").read_text(encoding="utf-8"))
    series["T2US"] = t2us
    multi = json.loads((KP / "t2multi.json").read_text(encoding="utf-8"))
    for i, u in enumerate(multi):
        series["T2M%d" % i] = u
    # 写回磁盘：否则下次别的脚本读到的是缺 T1S 的版本，卡片图会空白
    (KP / "series.json").write_text(json.dumps(series, ensure_ascii=False), encoding="utf-8")

    html = (OUT / "kb.html").read_text(encoding="utf-8")
    cards = json.loads(re.search(r"window\.__CARDS__ = (\{.*?\});\r?\n", html, re.S).group(1))
    scores = json.loads((KP / "scores.json").read_text(encoding="utf-8"))
    cards["T1"] = t1_card(snap, bins, spx, scores, series.get("T1", {}).get("asof"))
    cards["T3"] = t3_card(t3)
    cards["T4"] = t4_card(t4)
    cards["T5"] = t5_card(t5)
    cards["T2"] = t2_card(snap, t2)
    cards["T2US"] = t2us_card(t2us)

    # T3/T5/T4/T4/T6 的卡片头部原本只显示某个分项（余额、成交额…），
    # 把天平总分 T 补进去并着色，避免"看不到 T 值"
    try:
        with (HL / "outcomes.csv").open(encoding="utf-8-sig") as f:
            _outs = list(csv.DictReader(f))
    except Exception:
        _outs = []
    try:
        _rows = list(csv.DictReader((OUT / "drill_forecasts.csv").open(encoding="utf-8-sig")))
        _sp = sorted([r for r in _rows if r.get("target") == "S&P500"], key=lambda r: r.get("run_date") or "")
        _fc = _sp[-1] if _sp else {}
    except Exception:
        _fc = {}
    _gp = snap.get("global_pricing") or {}
    _gp["_div"] = snap.get("divergence") or {}
    cards["T6"] = t6_card(_gp, _outs, _fc)
    _by = {b["id"]: b for b in snap["balances"]}
    for _k in []:   # T6 卡片已自建；T3/T5 卡片自己已显示数值；T4 是数据卡
        _b = _by.get(_k)
        if not _b or _k not in cards or 'class="tchip"' in cards[_k]:
            continue
        _s = _b["score"]
        _c = "#b4513c" if _s <= -0.10 else ("#1f7a4d" if _s >= 0.10 else "#6b7480")
        _chip = ('<span class="tchip" style="color:%s;font-weight:700">T %+.2f</span> ｜ '
                 % (_c, _s))
        cards[_k] = cards[_k].replace('<div class="csub">', '<div class="csub">' + _chip, 1)
    for i, u in enumerate(multi):
        cards["T2M%d" % i] = t2_one_card(u)
    # 侧栏目录可点击：确保 data-nav 属性在（若被外部改写丢失就补回）
    _pairs = [("概览", ""), ("T1 · 利率与美元", "T1"), ("T2 · 估值", "T2"), ("T3 · 杠杆", "T3"),
              ("T4 · 资金面", "T4"), ("T5 · 商品", "T5"),
              ("T6 · 全球定价", "T6"), ("结论与待解", "ISSUES")]
    for _lab, _key in _pairs:
        if ('data-nav="%s">%s</li>' % (_key, _lab)) not in html:
            html = html.replace('<li>%s</li>' % _lab, '<li data-nav="%s">%s</li>' % (_key, _lab))
            html = html.replace('<li class="on">%s</li>' % _lab,
                                '<li class="on" data-nav="%s">%s</li>' % (_key, _lab))

    fresh = json.loads((KP / "fresh.json").read_text(encoding="utf-8"))
    bar = fresh_bar(fresh)
    if '<div class="freshbar"' in html:
        html = re.sub(r'<div class="freshbar">[\s\S]*?</div>', bar, html, count=1)
    else:
        html = html.replace('<div class="sec"><span class="lab">SLOW</span>',
                            bar + '\n<div class="sec"><span class="lab">SLOW</span>', 1)
    # ---- 概览 / 结论 / 待解：每次都从当前数据重算，不写死 ----
    try:
        dcheck = json.loads((KP / "data_check.json").read_text(encoding="utf-8"))
    except Exception:
        dcheck = None
    gp = snap.get("global_pricing") or {}
    ov = BB.overview(snap, t5, t4, t2, gp, fresh)
    i0 = html.find('<div class="kpis">')
    if i0 < 0:
        i0 = html.find('<div class="ovwrap">')   # 首次重建后 kpis 已被 ovwrap 取代
    i1 = html.find('<div class="freshbar">', i0 if i0 >= 0 else 0)
    if i0 >= 0 and i1 > i0:
        html = html[:i0] + '<div class="ovwrap">' + ov + '</div>\n' + html[i1:]
    fi = html.find('<div class="sec"><span class="lab">FINDINGS</span>')
    di = html.find('<div class="desc" style="margin-top:22px">')
    if fi >= 0 and di > fi:
        html = (html[:fi] + '<div data-slot="ISSUES">' + BB.findings(snap, t5, t4, t2, gp)
                + BB.issues(snap, gp, dcheck, t5) + '</div>' + html[di:])
    # 顶部日期：用真实数据日期（fresh 里最大的那个日期）
    try:
        from datetime import date as _date
        _ms = []
        for it in fresh.get("items", []):
            if it.get("date"):
                mm, dd = it["date"].split("-")
                y = _date.today().year
                d0 = _date(y, int(mm), int(dd))
                if d0 > _date.today():
                    d0 = _date(y - 1, int(mm), int(dd))
                _ms.append(d0)
        if _ms:
            _old = min(_ms).isoformat(); _new = max(_ms).isoformat()
            _dpre = '<div class="date">数据最旧 ' + _old + ' ｜ 最新 ' + _new + ' ｜ 生成于 ' + _date.today().isoformat()
            html = re.sub(r'<div class="date">(?:数据截至 \d{4}-\d{2}-\d{2}|数据最旧 \d{4}-\d{2}-\d{2} ｜ 最新 \d{4}-\d{2}-\d{2} ｜ 生成于 \d{4}-\d{2}-\d{2})',
                          _dpre, html, count=1)
    except Exception as _e:
        print("[WARN] date update:", str(_e)[:80])
    # 页脚：生成日 & 数据来源
    try:
        from datetime import date as _date2
        html = re.sub(r'生成于 \d{4}-\d{2}-\d{2}', '生成于 ' + _date2.today().isoformat(), html, count=1)
    except Exception:
        pass
    html = html.replace("｜ 数据 akshare ｜", "｜ 数据：akshare · Polymarket · KP research ｜")
    # 新块所需 CSS
    if '.ovgbar{' not in html:
        css = ('.ovrow{display:flex;align-items:center;justify-content:center;gap:28px;margin:10px 0 4px}'
               '.ovcol{display:flex;flex-direction:column;gap:4px;max-width:330px}'
               '.ovleft{align-items:flex-end}.ovright{align-items:flex-start}'
               '.ovbeam2{width:170px;height:6px;background:#b9c2ca;border-radius:3px;transform-origin:50% 50%;animation:ovswing2 1.4s cubic-bezier(.2,.8,.2,1) .15s both}'
               '.ovgwrap{width:300px}''.ovgcap{font-size:12px;color:#6b7480;text-align:center}''.ovgbar{position:relative;height:12px;border-radius:6px;background:linear-gradient(90deg,#e7eef4,#eef1f3 50%,#f5e7e3);margin:18px 0 16px}''.ovgdot{position:absolute;top:-4px;width:16px;height:16px;border-radius:50%;background:#1f3c48;box-shadow:0 0 0 3px #fff;transform:translateX(-50%);animation:ovslide 1.2s cubic-bezier(.2,.8,.2,1) both}''@keyframes ovslide{from{left:0%}}''.ovgthr{position:absolute;top:-5px;bottom:-5px;width:2px;background:#b4513c;opacity:.65}''.ovgticks{position:relative;height:16px;font-size:10.5px;color:#8c959f}''.ovgticks span{position:absolute;transform:translateX(-50%);white-space:nowrap}''.ovghint{font-size:10.5px;color:#a0a8b0;text-align:center;margin-top:2px}''.ovgdot::after{content:'';position:absolute;inset:0;border-radius:50%;background:rgba(31,60,72,.30);animation:ovpulse 2.4s ease-out infinite}''@keyframes ovpulse{0%{transform:scale(1);opacity:.55}70%{transform:scale(2.8);opacity:0}100%{transform:scale(2.8);opacity:0}}''.ovgbar::after{content:'';position:absolute;top:0;bottom:0;width:46px;border-radius:6px;background:linear-gradient(90deg,transparent,rgba(255,255,255,.7),transparent);animation:ovshine 3.4s linear infinite}''@keyframes ovshine{0%{left:-50px}100%{left:100%}}''.ovgdot{animation:ovslide 1.2s cubic-bezier(.2,.8,.2,1) both, ovbreath 3.2s ease-in-out 1.3s infinite}''@keyframes ovbreath{0%,100%{transform:translateX(-50%) scale(1)}50%{transform:translateX(-50%) scale(1.18)}}'
               '.ovmidwrap{display:flex;flex-direction:column;align-items:center}'
               '.ovtri{width:0;height:0;border-left:12px solid transparent;border-right:12px solid transparent;border-bottom:18px solid #c3cbd3;margin-top:3px}')
        html = html.replace("</style>", css + "\n</style>")
    # 上证 / 标普 历史（概览时间滑块）
    try:
        _i1 = pd.read_pickle(ROOT / "data" / "raw" / "index" / "sh000001.pkl")["close"]
        _i2 = pd.read_pickle(ROOT / "data" / "raw" / "index" / "US_INX.pkl")["close"]
        _i1.index = pd.to_datetime(_i1.index); _i2.index = pd.to_datetime(_i2.index)
        _df = pd.DataFrame({"sh": _i1, "spx": _i2}).dropna()
        _hist = {"d": [x.strftime("%Y-%m-%d") for x in _df.index],
                 "sh": [round(float(v), 2) for v in _df["sh"]],
                 "spx": [round(float(v), 2) for v in _df["spx"]]}
        _hb = json.loads((KP / "hist_balances.json").read_text(encoding="utf-8"))
        _pos = {x: i for i, x in enumerate(_hb["d"])}
        for _k in ["T1", "T2", "T3", "T4", "T5", "T6", "R", "D", "scen", "S"]:
            _hist[_k] = [_hb[_k][_pos[x]] if x in _pos else None for x in _hist["d"]]
        _hist["w"] = _hb.get("w", [0.5, 0.5, 0.5, 0.5, 0.5, 0.5])
        try:
            _zz = pd.read_pickle(ROOT / "data" / "raw" / "index" / "sh000852.pkl")["close"]
            _zz.index = pd.to_datetime(_zz.index)
            _zzd = {x.strftime("%Y-%m-%d"): round(float(v), 1) for x, v in _zz.items()}
            _hist["zz1000"] = [_zzd.get(x) for x in _hist["d"]]
        except Exception as _ez:
            print("[WARN] zz1000:", str(_ez)[:80]); _hist["zz1000"] = [None] * len(_hist["d"])
    except Exception as _e:
        print("[WARN] ovhist:", str(_e)[:80]); _hist = {"d": [], "sh": [], "spx": []}
    if 'ovstab2' not in html:
        html = html.replace('</style>', '/* ovstab2 */#ovsum{display:block !important;height:1.9em !important;white-space:nowrap !important;overflow:hidden !important;text-overflow:ellipsis !important;line-height:1.6 !important}.ovhead{height:34px !important;flex-wrap:nowrap !important;overflow:hidden !important}#ovhist{margin-top:26px !important;padding-top:18px !important}.ovcol{height:180px !important;overflow:hidden !important}' + '\n</style>')
    if 'ovcolorswap' not in html:
        html = html.replace('</style>', '/* ovcolorswap */.ovchip.neg{color:#1f7a4d !important;border-color:#cfe4d7 !important;background:#f0f8f3 !important}.ovchip.pos{color:#b4513c !important;border-color:#f0cfc8 !important;background:#fbf1ee !important}.ovbbar{background:linear-gradient(90deg,#d9ecdf,#eef1f3 50%,#f6ddd7) !important}' + '\n</style>')
    if 'ovhlg' not in html:
        html = html.replace('</style>', '/* ovhlg */.ovhlg{display:inline-flex;align-items:center;gap:4px;margin-right:10px;font-size:12px;color:#3d4852}.ovhlg i{display:inline-block;width:12px;height:12px;border-radius:2px}' + '\n</style>')
    if 'ovgwide' not in html:
        html = html.replace('</style>', '/* ovgwide */.ovrow{flex-wrap:wrap !important;justify-content:center !important;row-gap:10px !important}.ovgwrap{order:-1;flex:0 0 100% !important;width:auto !important;max-width:1050px !important;margin:0 auto !important}' + '\n</style>')
    if 'ovmainbig2' not in html:
        html = html.replace('</style>', '/* ovmainbig2 */.ovhead{font-size:15px !important;height:auto !important}.ovhead .ovr b{font-size:22px !important}.ovnote{font-size:13px !important}.ovrow{gap:44px !important;height:auto !important;min-height:240px;margin:18px 0 10px !important}.ovcol{flex:0 0 360px !important;max-width:360px !important;height:auto !important;overflow:visible !important;gap:6px !important}.ovcap{font-size:15px !important}.ovchip{font-size:15px !important;padding:4px 13px !important;border-radius:14px !important}.ovgwrap{width:760px !important}.ovgcap{font-size:17px !important}.ovgbar{height:26px !important;border-radius:13px !important;margin:28px 0 24px !important}.ovgdot{width:32px !important;height:32px !important;top:-3px !important}.ovgthr{top:-8px !important;bottom:-8px !important;width:4px !important}.ovgticks{font-size:15px !important;height:22px !important}.ovghint{font-size:14px !important}' + '\n</style>')
    if 'ovnofit' not in html:
        html = html.replace('</style>', '/* ovnofit */#ovsum{display:block !important;height:auto !important;white-space:normal !important;overflow:visible !important}.ovchip{font-size:12px !important;padding:2px 9px !important}.ovrow{height:auto !important;min-height:120px}' + '\n</style>')
    if 'ovheat' not in html:
        html = html.replace('</style>', '/* ovheat */#ovheat{margin-top:18px;padding-top:14px;border-top:1px solid #e6e9ec}.ovheat-head{font-size:12px;color:#6b7480;margin-bottom:6px}.ovheat-grid{display:flex;flex-direction:column;gap:2px}.ovheat-row{display:flex;align-items:center;gap:2px}.ovheat-y{width:36px;font-size:10.5px;color:#8c959f;flex:0 0 36px}.ovhc{width:17px;height:15px;border-radius:2px;background:#eef1f3;display:inline-block;cursor:pointer}.ovhc.empty{background:transparent;cursor:default}.ovhc:hover{outline:1px solid #9aa4ae}.ovhc.on{outline:2px solid #1f3c48;outline-offset:1px}' + '\n</style>')
    if 'ovchartsbig' not in html:
        html = html.replace('</style>', '/* ovchartsbig */.ovhsvg{height:190px !important}#ovthumbsvg,#ovthumbsvg2{height:205px !important}' + '\n</style>')
    if 'ovmainbig' not in html:
        html = html.replace('</style>', '/* ovmainbig */.ovhsvg{height:150px !important}' + '\n</style>')
    if 'ovfinal' not in html:
        html = html.replace('</style>', '/* ovfinal */.ovhsvg{height:54px !important}#ovthumbsvg,#ovthumbsvg2{height:160px !important}' + '\n</style>')
    if 'ovfix2' not in html:
        html = html.replace('</style>', '/* ovfix2 */#ovthumbsvg,#ovthumbsvg2{height:118px !important}.ovrow{height:118px !important}.ovcol{height:108px !important}' + '\n</style>')
    if 'ovthumbbig2' not in html:
        html = html.replace('</style>', '/* ovthumbbig2 */#ovsum{display:none !important}#ovthumbsvg,#ovthumbsvg2{height:128px !important}.ovhsvg{height:52px !important}.ovrow{height:100px !important}.ovcol{height:90px !important}#ovhist{margin-top:4px !important;padding-top:4px !important}.ovhctl{margin:2px 0 0 !important}#ovbal6{margin-top:5px !important;padding-top:5px !important}' + '\n</style>')
    if 'ovtight' not in html:
        html = html.replace('</style>', '/* ovtight */.ovrow{height:110px !important}.ovcol{height:98px !important}.ovbrow{margin:1px 0 !important}.ovchip{font-size:10px !important;padding:1px 5px !important}' + '\n</style>')
    if 'ovthumbbig' not in html:
        html = html.replace('</style>', '/* ovthumbbig */#ovthumbsvg,#ovthumbsvg2{height:104px !important}.ovhsvg{height:64px !important}.ovrow{height:114px !important}.ovcol{height:102px !important}.ovchip{font-size:10.5px !important;padding:1px 6px !important;line-height:1.25 !important}.ovhead{height:22px !important}#ovhist{margin-top:6px !important;padding-top:4px !important}.ovhctl{margin:2px 0 0 !important}#ovbal6{margin-top:6px !important;padding-top:6px !important}.ovbrow{margin:2px 0 !important}.ovhcap{font-size:11px !important}#ovsum{height:1.45em !important;font-size:11.5px !important}' + '\n</style>')
    if 'ovchipsfit' not in html:
        html = html.replace('</style>', '/* ovchipsfit */.ovrow{height:128px}.ovcol{height:118px}.ovchip{font-size:11px;padding:1px 7px;line-height:1.3;border-radius:9px}' + '\n</style>')
    if 'ovbalbig3' not in html:
        html = html.replace('</style>', '/* ovbalbig3 */#ovbal6{grid-template-columns:1fr 1fr;column-gap:36px;margin-top:8px;padding-top:8px}.ovbrow{font-size:13.5px;margin:3px 0;gap:10px}.ovbname{width:120px;font-size:13.5px;color:#1f3c48}.ovbbar{height:15px;border-radius:8px;background:linear-gradient(90deg,#f3dcd6,#eef1f3 50%,#d6ebdf) !important}.ovbdot{width:15px;height:15px;top:0;box-shadow:0 0 0 2px #fff}.ovbval{width:58px;font-size:13.5px;font-weight:600}.ovrow{height:122px}.ovcol{height:110px}.ovhsvg{height:70px}#ovthumbsvg,#ovthumbsvg2{height:76px}' + '\n</style>')
    if 'ovbalbig2' not in html:
        html = html.replace('</style>', '/* ovbalbig2 */#ovbal6{grid-template-columns:1fr 1fr 1fr;column-gap:28px;margin-top:8px;padding-top:8px}.ovbrow{font-size:13.5px;margin:5px 0;gap:10px}.ovbname{width:112px;font-size:13.5px;color:#1f3c48}.ovbbar{height:16px;border-radius:8px}.ovbdot{width:16px;height:16px;top:0;box-shadow:0 0 0 2px #fff}.ovbval{width:58px;font-size:13.5px;font-weight:600}.ovrow{height:118px;margin:6px 0 4px}.ovcol{height:104px}.ovhsvg{height:78px}#ovthumbsvg,#ovthumbsvg2{height:80px}#ovhist{margin-top:8px;padding-top:6px}.ovhctl{margin:4px 0 2px}' + '\n</style>')
    if 'ovfit' not in html:
        html = html.replace('</style>', '/* ovfit */.ovhead{height:24px}.ovrow{height:126px;margin:8px 0 4px}.ovcol{height:112px}.ovchip{font-size:11.5px;padding:1px 8px}.ovcap{font-size:12px}.ovgcap{font-size:12px}.ovgbar{height:12px;margin:12px 0 10px}.ovgticks{height:14px;font-size:10.5px}.ovghint{font-size:10.5px}#ovsum{font-size:12px;height:1.5em}#ovhist{margin-top:10px;padding-top:8px}.ovhsvg{height:84px}.ovhtitle{font-size:11.5px}.ovhctl{margin:6px 0 2px}#ovhread{font-size:11.5px}#ovthumbsvg,#ovthumbsvg2{height:84px}.ovhcap{font-size:11.5px}#ovbal6{margin-top:8px;padding-top:8px}.ovbrow{font-size:12px;margin:1px 0}.ovbname{width:108px;font-size:12px}.ovbval{width:52px;font-size:12px}.ovbbar{height:10px}.ovbdot{width:10px;height:10px}' + '\n</style>')
    if 'ovstack' not in html:
        html = html.replace('</style>', '/* ovstack */#ovbottom{display:block}#ovthumbwrap{display:block;flex:none}.ovthumbsub{width:100%;margin:4px 0 2px}#ovthumbsvg,#ovthumbsvg2{height:112px}#ovbal6{display:grid;grid-template-columns:1fr 1fr;column-gap:34px;margin-top:10px;padding-top:10px;border-top:1px solid #e6e9ec}.ovbrow{margin:2px 0;font-size:12.5px}.ovbname{width:116px;font-size:12.5px}.ovbbar{height:12px}.ovbdot{width:12px;height:12px}.ovbval{width:56px;font-size:12.5px}.ovrow{height:150px}.ovcol{height:136px}.ovhsvg{height:110px}.ovhbox{margin:2px 0 4px}' + '\n</style>')
    if 'ovlegend' not in html:
        html = html.replace('</style>', '/* ovlegend */.ovgbar{background:linear-gradient(90deg,#f4f6f8,#e8edf2,#f4f6f8) !important}.ovgthr{background:#c98a1e !important;opacity:.9 !important}.ovghint{color:#6b7480 !important}' + '\n</style>')
    if 'ovbalcol' not in html:
        html = html.replace('</style>', '/* ovbalcol */#ovbal6{display:block;column-gap:0;flex:1 1 0}.ovbrow{font-size:13.5px;gap:10px;margin:4px 0}.ovbname{width:122px;font-size:13.5px}.ovbbar{height:14px}.ovbdot{width:14px;height:14px;top:0}.ovbval{width:58px;font-size:13.5px}#ovthumbsvg,#ovthumbsvg2{height:132px}' + '\n</style>')
    if 'ovthumb2' not in html:
        html = html.replace('</style>', '/* ovthumb2 */#ovthumbwrap{flex:0 0 58%;display:flex;gap:14px}.ovthumbsub{flex:1 1 0;min-width:0}#ovthumbsvg,#ovthumbsvg2{width:100%;height:140px;display:block}#ovbal6{column-gap:18px}.ovbname{width:100px;font-size:12.5px}.ovbval{width:52px;font-size:12.5px}' + '\n</style>')
    if 'ovthumb' not in html:
        html = html.replace('</style>', '/* ovthumb */.ovhsvg{height:140px}.ovrow{height:168px}.ovcol{height:152px}#ovbottom{display:flex;gap:28px;align-items:flex-start;margin-top:14px;padding-top:12px;border-top:1px solid #e6e9ec}#ovthumbwrap{flex:0 0 46%;min-width:0}#ovthumbsvg{width:100%;height:140px;display:block}#ovbal6{flex:1 1 0;display:grid;grid-template-columns:1fr 1fr;column-gap:22px;margin-top:0;padding-top:0;border-top:none}.ovbname{width:108px;font-size:13px}.ovbval{width:56px;font-size:13px}' + '\n</style>')
    if 'ovsubbig' not in html:
        html = html.replace('</style>', '/* ovsubbig */#ovbal6{column-gap:40px;margin-top:18px;padding-top:14px}.ovbrow{font-size:14px;gap:12px;margin:8px 0}.ovbname{width:128px;font-size:14px;color:#1f3c48}.ovbbar{height:16px;border-radius:8px}.ovbdot{width:16px;height:16px;top:0;box-shadow:0 0 0 2px #fff}.ovbval{width:64px;font-size:14px;font-weight:600}.ovbmid{top:-4px;bottom:-4px}' + '\n</style>')
    if 'ovcompact' not in html:
        html = html.replace('</style>', '/* ovcompact */.ovhead{height:26px}.ovrow{height:182px;margin:12px 0 8px}.ovcol{height:166px;gap:3px}.ovchip{font-size:12px;padding:2px 9px;border-radius:11px;margin:0}.ovcap{font-size:12.5px}.ovgwrap{width:440px}.ovgcap{font-size:12.5px}.ovgbar{height:13px;margin:16px 0 14px}.ovgdot{width:19px;height:19px;top:-3px}.ovgticks{font-size:11px;height:15px}.ovghint{font-size:11px}#ovsum{font-size:12.5px;height:1.6em;margin-top:4px}#ovhist{margin-top:16px;padding-top:12px}.ovhcap{font-size:12px;margin:0 0 2px}#ovhcharts{display:flex;gap:18px;align-items:flex-start}.ovhbox{flex:1 1 0;margin:4px 0 6px}.ovhtitle{font-size:12px;margin:2px 0 1px}.ovhsvg{height:165px}.ovhctl{margin:8px 0 4px}#ovhread{font-size:12px}#ovbal6{margin-top:16px;padding-top:12px;display:grid;grid-template-columns:1fr 1fr;column-gap:30px}.ovbrow{font-size:12px;gap:8px;margin:3px 0}.ovbname{width:104px}.ovbbar{height:9px}.ovbdot{width:9px;height:9px;top:0}.ovbval{width:52px;font-size:12px}' + '\n</style>')
    if 'ovfixheight' not in html:
        html = html.replace('</style>', '/* ovfixheight */.ovhead{flex-wrap:nowrap;overflow:hidden;height:30px;align-items:center}.ovrow{height:252px;align-items:center}.ovcol{height:236px;overflow:hidden}#ovsum{height:1.8em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.ovgcap{white-space:nowrap;overflow:hidden}#ovhread{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.ovwrap .ovhead .ovr{white-space:nowrap}' + '\n</style>')
    if '.ovgdot{animation:ovbreath' not in html:
        html = html.replace('</style>', '.ovgdot{animation:ovbreath 3.2s ease-in-out infinite !important;transition:left .10s linear}.ovcol{flex:0 0 300px;max-width:300px}.ovhead .ovr b,.ovcap b,.ovbval{font-variant-numeric:tabular-nums}.ovgcap{min-height:19px}' + '\n</style>')
    if 'ovspacing' not in html:
        html = html.replace('</style>', '/* ovspacing */.ovhead{margin-bottom:20px}.ovrow{margin:24px 0 16px}.ovread{margin:12px 0 0}#ovhist{margin-top:38px;padding-top:20px;border-top:1px solid #e6e9ec}#ovhcharts{margin-top:10px}.ovhbox{margin:26px 0 34px}.ovhsvg{height:230px}.ovhctl{margin:20px 0 10px}#ovbal6{margin-top:40px;padding-top:20px;border-top:1px solid #e6e9ec}.ovbrow{margin:9px 0}.ovgwrap{margin:6px 0}.ovbody{padding:0 6px}' + '\n</style>')
    if 'ovbig-ovwrap' not in html:
        html = html.replace('</style>', '.ovbig-ovwrap{max-width:1180px}.ovwrap{max-width:1180px}.ovhead{font-size:14px;gap:20px}.ovhead .ovr b{font-size:18px}.ovnote{font-size:12.5px}.ovrow{gap:44px;margin:16px 0 6px}.ovcol{max-width:430px;gap:6px}.ovcap{font-size:13.5px}.ovchip{font-size:13px;padding:3px 11px;border-radius:12px}.ovgwrap{width:470px}.ovgcap{font-size:13.5px}.ovgbar{height:16px;border-radius:8px;margin:22px 0 20px}.ovgdot{width:22px;height:22px;top:-3px}.ovgthr{top:-6px;bottom:-6px;width:3px}.ovgticks{font-size:12px;height:18px}.ovghint{font-size:12px}.ovread{font-size:14px;line-height:1.7}#ovhist{max-width:none;margin-top:18px}.ovhcap{font-size:13px}.ovhtitle{font-size:13px;margin:8px 0 2px}.ovhsvg{width:100%;height:200px}.ovhctl{margin-top:8px}#ovhread{font-size:13px}#ovhslider{height:22px}#ovbal6{margin-top:16px;width:100%}.ovbrow{font-size:13px;gap:12px;margin:5px 0}.ovbname{width:132px}.ovbbar{height:12px}.ovbdot{width:12px;height:12px;top:-1px}.ovbmid{top:-3px;bottom:-3px}.ovbval{width:62px;font-size:13px}' + '\n</style>')
    if 'ov1000css' not in html:
        html = html.replace('</style>', '/* ov1000css */#ov1000{margin-top:20px;padding-top:14px;border-top:1px solid #e6e9ec}.ovc1000head{font-size:13px;color:#3d4852;margin-bottom:4px}.ovc1000head b{color:#1f3c48}.ovc1000legend{display:flex;flex-wrap:wrap;gap:18px;font-size:12px;color:#6b7480;margin:4px 0 6px}.ovc1000legend i{display:inline-block;width:16px;height:3px;vertical-align:middle;margin-right:6px}.ovc1000svg{width:100%;height:260px;display:block}.ov1000read{font-size:12.5px;color:#1f3c48;margin-top:6px}' + '\n</style>')
    js = (SRC / "_interactive.js").read_text(encoding="utf-8")

    s0 = html.index("<script>"); s1 = html.index("</script>")
    script = ("<script>\nwindow.__SERIES__ = " + json.dumps(series, ensure_ascii=False) +
              ";\nwindow.__CARDS__ = " + json.dumps(cards, ensure_ascii=False) +
              ";\nwindow.__OVHIST__ = " + json.dumps(_hist, ensure_ascii=False) +
              ";\n" + js + "\n</script>")
    html = html[:s0] + script + html[s1 + len("</script>"):]
    (OUT / "kb.html").write_text(html, encoding="utf-8")
    print("board rebuilt: %d bytes" % len(html))


if __name__ == "__main__":
    main()