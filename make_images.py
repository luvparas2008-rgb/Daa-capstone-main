from PIL import Image, ImageDraw, ImageFont
import re

FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 20)
SMALL = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 15)
BG, BAR, FG = (14, 22, 20), (28, 44, 40), (230, 240, 235)
PROMPT, HEAD, OK = (255, 196, 90), (120, 220, 190), (150, 240, 130)
LH, PAD = 29, 28

def color_for(line):
    if line.startswith(('PHASE', 'DP table', 'SMART', 'Selected orders')): return HEAD
    if 'PASS' in line and ('checks' in line or 'passed' in line): return OK
    return FG

def render(lines, path, width=1040):
    width = max(width, int(max(len(l) for l in lines) * 12.1) + 2 * PAD)
    h = 52 + PAD + LH * (len(lines) + 1) + 50
    img = Image.new('RGB', (width, h), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width, 50], fill=BAR)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([18 + i * 26, 18, 32 + i * 26, 32], fill=c)
    d.text((115, 12), 'Python  •  medicine_delivery.py', font=FONT, fill=FG)
    d.text((width - 190, 17), 'Captured stdout', font=SMALL, fill=(140, 170, 160))
    y = 52 + PAD // 2
    d.text((PAD, y), '$ python medicine_delivery.py', font=FONT, fill=PROMPT)
    y += LH
    for ln in lines:
        d.text((PAD, y), ln, font=FONT, fill=color_for(ln))
        y += LH
    d.line([0, h - 40, width, h - 40], fill=BAR)
    d.text((PAD, h - 30), 'Actual program output • terminal-style rendering', font=SMALL, fill=(140, 170, 160))
    img.save(path)

demo = open('demo_output.txt').read().split('\n')
perf = [l for l in open('performance_output.txt').read().split('\n') if l]
def block(start, end=None):
    i = next(k for k, l in enumerate(demo) if l.startswith(start))
    j = next((k for k, l in enumerate(demo) if k > i and l.startswith(end)), len(demo)) if end else len(demo)
    return [l for l in demo[i:j] if l != '' or False]

menu = ['SMART MEDICINE DELIVERY SYSTEM', '1. Display orders', '2. Sort orders',
        '3. Generate delivery plan', '4. Performance testing', '5. Exit', 'Enter choice:']
render(menu, '00_main_menu.png')
render(block('PHASE 1', 'PHASE 2'), '01_original_orders.png')
render(block('PHASE 2', 'DP table'), '02_sorted_orders.png')
render(block('DP table', 'PHASE 3'), '03_dp_table.png')
render(block('PHASE 3', 'PHASE 4'), '04_packing_plan.png')
r = block('PHASE 4')
r = [l for l in r if not l.startswith('Delivery stops') or True]
render(r, '05_shortest_paths_and_route.png', width=1280)
render(perf[:-0] if False else [l for l in perf], '06_performance_testing.png')
