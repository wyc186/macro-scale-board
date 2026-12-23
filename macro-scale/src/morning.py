# -*- coding: utf-8 -*-
"""09:30 晨间数据刷新。

为什么需要它：20:00 的 nightly 太早 —— 两融、期货日线、PE/PB/宽度等 T+1 数据
到次日早上才出。以前只在 20:00 拉一次，所以看板上的 T2/T3/T4 经常落后 1-3 天（没人报警）。
本脚本：补数据 → 重算快照 → 重建看板（含概览/结论/待解/数据自检）。
不跑 drill 预测（那是 20:00 的活）。
"""
import subprocess
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def run(script, *args):
    label = " ".join([script, *args])
    print(f"--- {label} ---", flush=True)
    r = subprocess.run([sys.executable, script, *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(r.stdout[-1500:])
        print(r.stderr[-1500:])
        raise SystemExit(f"{label} failed")
    return r.stdout


if __name__ == "__main__":
    out_all = run("fetch.py", "all")
    out_pb = run("fetch.py", "pb")
    for line in (out_all + out_pb).splitlines():
        if "[WARN]" in line or "failed=" in line:
            print(line, flush=True)
    # 美股收盘（05:00 北京）之后才有的数据：drill.us_close 会判旧并重拉
    try:
        import drill
        _u = drill.us_close()
        print("US_INX", _u.index[-1].date(), flush=True)
    except BaseException as e:
        print("[WARN] US_INX 刷新失败:", str(e)[:120], flush=True)
    try:
        print(run("fetch_kp.py").strip())
    except BaseException as e:
        print("[WARN] KP 抓取失败，沿用缓存:", str(e)[:120], flush=True)
    run("snapshot.py")
    run("refresh_board.py")
    # publish to GitHub Pages (if token configured)
    try:
        import os
        from pathlib import Path as _P
        _tok = os.environ.get('GH_TOKEN') or (str(_P(os.environ.get('USERPROFILE','')) / '.config' / 'macro-scale' / 'gh_token.txt'))
        if _tok and (_tok != 'None'):
            _ps1 = str(_P(__file__).resolve().parent.parent / 'publish_ghpages.ps1')
            _pr = subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',_ps1], capture_output=True, text=True, encoding='utf-8', errors='replace')
            print('[publish]', ((_pr.stdout or '') + (_pr.stderr or '')).strip()[-300:], flush=True)
    except BaseException as _e:
        print('[WARN] publish:', str(_e)[:120], flush=True)
    print("morning done", flush=True)
