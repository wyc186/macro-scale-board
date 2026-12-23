# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
for fn in ["nightly.py", "morning.py"]:
    p = Path(fn); s = p.read_text(encoding="utf-8")
    needle = 'run("refresh_board.py")'
    if needle not in s:
        print(fn, "refresh_board call missing"); continue
    if "publish_ghpages.ps1" not in s:
        idx = s.rindex(needle)
        eol = s.index("\n", idx) + 1
        add = (
            "    # publish to GitHub Pages (if token configured)\n"
            "    try:\n"
            "        import os\n"
            "        from pathlib import Path as _P\n"
            "        _tok = os.environ.get('GH_TOKEN') or (str(_P(os.environ.get('USERPROFILE','')) / '.config' / 'macro-scale' / 'gh_token.txt'))\n"
            "        if _tok and (_tok != 'None'):\n"
            "            _ps1 = str(_P(__file__).resolve().parent.parent / 'publish_ghpages.ps1')\n"
            "            _pr = subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',_ps1], capture_output=True, text=True, encoding='utf-8', errors='replace')\n"
            "            print('[publish]', ((_pr.stdout or '') + (_pr.stderr or '')).strip()[-300:], flush=True)\n"
            "    except BaseException as _e:\n"
            "        print('[WARN] publish:', str(_e)[:120], flush=True)\n"
        )
        s = s[:eol] + add + s[eol:]
        p.write_text(s, encoding="utf-8")
        print(fn, "publish step added")
    else:
        print(fn, "already has publish")
