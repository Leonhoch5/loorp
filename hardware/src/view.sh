. /home/claude/loorp/hardware/env.sh; f=$1; o=$2; L=${3:-F.Cu,F.Mask,F.Fab,F.Courtyard,Edge.Cuts}; $K pcb export svg $f -o /tmp/loorp/v.svg -l $L --page-size-mode 2 --exclude-drawing-sheet >/dev/null && rsvg-convert -h 1100 /tmp/loorp/v.svg -o $o 2>/dev/null || python3 - <<P
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':1700,'height':1050}); s=open('/tmp/loorp/v.svg').read(); g.set_content('<body style="margin:0;background:#fff"><style>svg{width:1700px;height:1040px}</style>'+s[s.find('<svg'):]); g.screenshot(path='$o'); b.close()
P
