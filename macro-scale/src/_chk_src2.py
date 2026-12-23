import sys
sys.stdout.reconfigure(encoding='utf-8')
s = open('refresh_board.py', encoding='utf-8').read()
i = s.find('ovbreath')
print(s[i-600:i+200])
