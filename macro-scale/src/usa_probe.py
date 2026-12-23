import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except: pass
import akshare as ak
ns=[n for n in dir(ak) if n.startswith("macro_usa")]
print([n for n in ns if any(k in n for k in ["retail","pce","personal","income","consumer"])])