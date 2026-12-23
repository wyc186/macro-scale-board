import sys, inspect
sys.stdout.reconfigure(encoding='utf-8')
import akshare as ak
print(inspect.signature(ak.fund_scale_change_em))
src = inspect.getsource(ak.fund_scale_change_em)
print(src[:800])
