import sys
sys.stdout.reconfigure(encoding='utf-8')
from PIL import Image
im = Image.open('../outputs/kb_preview.png').convert('RGB')
print(im.size)
# scan bottom area for colored cells: report distinct dark red/green presence
w,h = im.size
import collections
reds=greens=0
for y in range(int(h*0.60), h):
    for x in range(0, w, 3):
        r,g,b = im.getpixel((x,y))
        if r>120 and r>g+30 and r>b+30: reds+=1
        if g>100 and g>r+20 and g>b+10: greens+=1
print('red pixels', reds, 'green pixels', greens)
