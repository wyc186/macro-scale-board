# -*- coding: utf-8 -*-
"""20:00 夜间流程：先刷新五架天平（快照），再做预测。

顺序很重要：预测里的 tilt 来自天平，天平不刷新就等于用昨天的判断。
"""
import subprocess
import sys

# Windows 控制台默认 GBK，drill/看板输出里有 utf-8 字符，不重设会 UnicodeEncodeError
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
        print(r.stdout[-2000:])
        print(r.stderr[-2000:])
        raise SystemExit(f"{label} failed")
    return r.stdout


if __name__ == "__main__":
    # 0) 底层数据每天刷新一次；不刷新等于用昨天的数算今天的判断
    out_all = run("fetch.py", "all")
    out_pb = run("fetch.py", "pb")
    # 取数失败的警告要浮出来（fetch 现在不会因单个数据源失败而中断）
    for line in (out_all + out_pb).splitlines():
        if "[WARN]" in line or "failed=" in line:
            print(line, flush=True)
    # 0.5) KP research 的商品情绪（外部原始数据，失败不阻塞）
    try:
        out_kp = run("fetch_kp.py")
        print(out_kp.strip(), flush=True)
    except BaseException as e:
        print("[WARN] KP 商品情绪抓取失败，沿用缓存:", str(e)[:120], flush=True)
    snap = run("snapshot.py")
    pred = run("drill.py")
    # 3) 看板：所有派生值重算后重建（不许手工改 HTML）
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
    tail = [l for l in snap.splitlines() if '"R"' in l or '"scenario"' in l]
    print("snapshot:", " ".join(tail))
    print(pred)