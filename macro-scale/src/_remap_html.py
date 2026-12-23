import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
p = Path('../outputs/kb.html')
html = p.read_text(encoding='utf-8')
i = html.index('<script>')
head, rest = html[:i], html[i:]
def remap(s):
    s = s.replace("T7", "\x01").replace("T6", "\x02").replace("T5", "\x03")
    s = s.replace("\x01", "T6").replace("\x02", "T5").replace("\x03", "T4")
    return s
head2 = remap(head)
p.write_text(head2 + rest, encoding='utf-8')
print('static remapped; nav snippet:')
j = head2.find('class="nav"')
print(head2[j:j+420].replace('\n',' '))
