# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('refresh_board.py'); s = p.read_text(encoding='utf-8')
n = s.count("content:\\\\'\\\\'")
print("bad escapes:", n)
s = s.replace("content:\\\\'\\\\'", "content:''")
p.write_text(s, encoding='utf-8')
print("fixed")
