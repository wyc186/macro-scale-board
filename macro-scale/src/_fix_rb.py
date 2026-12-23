# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('refresh_board.py'); s = p.read_text(encoding='utf-8')
def rep(a, b, label):
    global s
    if a not in s:
        print('MISS:', label); return
    s = s.replace(a, b, 1); print('ok', label)

rep("'<span class=\"fnote\">橙色 = 超过 3 天未更新</span></div>')",
    "'<span class=\"fnote\">橙色 = 超过 3 天未更新（自然日）；「结论与待解」按交易日滞后判定</span></div>')",
    "freshbar legend")
old_date = """        if _ms:
            html = re.sub(r'(<div class="date">数据截至 )\\d{4}-\\d{2}-\\d{2}',
                          r'\\g<1>' + max(_ms).isoformat(), html, count=1)
    except Exception as _e:
        print("[WARN] date update:", str(_e)[:80])"""
new_date = """        if _ms:
            _old = min(_ms).isoformat(); _new = max(_ms).isoformat()
            html = re.sub(r'<div class="date">数据截至 \\d{4}-\\d{2}-\\d{2}',
                          '<div class="date">数据最旧 ' + _old + ' ｜ 最新 ' + _new + ' ｜ 生成于 ' + _date.today().isoformat(),
                          html, count=1)
    except Exception as _e:
        print("[WARN] date update:", str(_e)[:80])
    # 页脚：生成日 & 数据来源
    try:
        from datetime import date as _date2
        html = re.sub(r'生成于 \\d{4}-\\d{2}-\\d{2}', '生成于 ' + _date2.today().isoformat(), html, count=1)
    except Exception:
        pass
    html = html.replace("｜ 数据 akshare ｜", "｜ 数据：akshare · Polymarket · KP research ｜")"""
rep(old_date, new_date, "header date + footer")
p.write_text(s, encoding='utf-8')
q = Path('export_fresh.py'); t = q.read_text(encoding='utf-8')
old = '("市净率", CACHE / "all_pb.pkl"), ("ETF 份额", CACHE / "etf_flow.pkl")]'
new = '("市净率", CACHE / "all_pb.pkl"), ("ETF 份额", CACHE / "etf_flow.pkl"),\n            ("宽度", RAW / "width.pkl")]'
if old in t:
    t = t.replace(old, new, 1); q.write_text(t, encoding='utf-8'); print('ok width fresh item')
else:
    print('MISS width fresh item')
