#!/usr/bin/env python3
"""Draws scope-front.svg: the DS1104Z Plus front panel in SillyScoper's layout units (1500 x 1001)."""
import math, sys
o = []
def a(s): o.append(s)
def pts(p): return ' '.join(f'{x:.1f},{y:.1f}' for x, y in p)
def poly(p, **k): a(f'<polygon points="{pts(p)}" {attrs(k)}/>')
def attrs(k): return ' '.join(f'{n.replace("_", "-")}="{v}"' for n, v in k.items())
def rect(x, y, w, h, r=0, **k): a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" {attrs(k)}/>')
def circ(x, y, r, **k): a(f'<circle cx="{x}" cy="{y}" r="{r}" {attrs(k)}/>')
def path(d, **k): a(f'<path d="{d}" {attrs(k)}/>')
SANS = "'Helvetica Neue',Helvetica,Arial,sans-serif"
HUM = "'Lucida Grande','Segoe UI','Trebuchet MS',Verdana,sans-serif"
def text(s, x, y, size, w=None, font=SANS, weight=400, fill='#1d1d1f', anchor='middle', rot=None, **k):
    tl = f' textLength="{w}" lengthAdjust="spacingAndGlyphs"' if w else ''
    tr = f' transform="rotate({rot} {x} {y})"' if rot is not None else ''
    a(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{tl}{tr} {attrs(k)}>{s}</text>')

INK, LINE, TAB = '#1d1d1f', '#8b9396', '#c6c5bf'
BODY, PANEL = '#e6e3de', '#ebe8e3'

a('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1500 1001" width="4500" height="3003">')
a('''<defs>
<linearGradient id="gBody" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#eeebe7"/><stop offset=".08" stop-color="#e6e3de"/><stop offset=".9" stop-color="#e3dfda"/><stop offset="1" stop-color="#d3cec8"/></linearGradient>
<linearGradient id="gKey" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7f9aa6"/><stop offset=".5" stop-color="#698792"/><stop offset="1" stop-color="#57727d"/></linearGradient>
<linearGradient id="gKeyL" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#cfe1ec"/><stop offset="1" stop-color="#a9c4d4"/></linearGradient>
<linearGradient id="gFace" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f7f4f1"/><stop offset="1" stop-color="#e9e5e1"/></linearGradient>
<linearGradient id="gGrey" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e6e6e4"/><stop offset="1" stop-color="#d6d6d3"/></linearGradient>
<linearGradient id="gGreen" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c9f04a"/><stop offset="1" stop-color="#a9dc2a"/></linearGradient>
<radialGradient id="gKnob" cx=".42" cy=".36" r=".75"><stop offset="0" stop-color="#fbfaf8"/><stop offset=".6" stop-color="#ebe8e4"/><stop offset="1" stop-color="#c9c5be"/></radialGradient>
<radialGradient id="gCap" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="#ffffff"/><stop offset=".7" stop-color="#f0ede9"/><stop offset="1" stop-color="#dcd8d2"/></radialGradient>
<radialGradient id="gBnc" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="#fdfdfd"/><stop offset=".55" stop-color="#c9c9c9"/><stop offset="1" stop-color="#7d7d7d"/></radialGradient>
<linearGradient id="gPad" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f1eeeb"/><stop offset="1" stop-color="#e2ded9"/></linearGradient>
<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2.2"/></filter>
</defs>''')

# ---- body -----------------------------------------------------------------
poly([(308.8, 826), (455.3, 826), (455.3, 852), (450, 859.6), (310.5, 859.6), (308.8, 856)], fill='#d9d4ce', stroke='#bdb7b0', stroke_width=1, stroke_linejoin='round')
poly([(1037.2, 826), (1187.8, 826), (1187.8, 856), (1185, 859.7), (1046, 859.7), (1037.2, 851)], fill='#d9d4ce', stroke='#bdb7b0', stroke_width=1, stroke_linejoin='round')
rect(175, 271, 1148, 557, 26, fill='url(#gBody)', stroke='#bfb9b2', stroke_width=1.2)
path('M 201 276 H 1297', stroke='#f7f5f2', stroke_width=2, stroke_linecap='round', fill='none')

# logo plate
poly([(273, 306), (299, 289.2), (670, 289.2), (695, 314), (692, 318.3), (282, 318.3)], fill='#eae7df', stroke='#cdc8c0', stroke_width=1, stroke_linejoin='round')
text('RIGOL', 302, 311, 23, 82.4, font="Georgia,'Times New Roman',serif", weight=700, fill='#2b62b4', anchor='start')
text('DS1104', 392.6, 309.8, 14.8, 55.9, anchor='start', fill='#2a2a2c')
# the brush-stroke Z, traced from the close-up photo (photo px -> panel units)
ZP = lambda x, y: f'{448.5 + (x - 468) / 5.66:.2f} {309.8 + (y - 795) / 5.66:.2f}'
path('M ' + ZP(503, 752) + ' Q ' + ZP(503, 738) + ' ' + ZP(516, 737) + ' Q ' + ZP(552, 737) + ' ' + ZP(597, 725)
     + ' Q ' + ZP(604, 729) + ' ' + ZP(598, 736) + ' L ' + ZP(538, 776) + ' Q ' + ZP(575, 772) + ' ' + ZP(614, 779)
     + ' Q ' + ZP(580, 786) + ' ' + ZP(540, 797) + ' Q ' + ZP(505, 808) + ' ' + ZP(488, 807) + ' Q ' + ZP(480, 801) + ' ' + ZP(489, 792)
     + ' L ' + ZP(556, 744) + ' Q ' + ZP(530, 746) + ' ' + ZP(513, 749) + ' Q ' + ZP(508, 750) + ' ' + ZP(503, 752) + ' Z', fill='#1d1d1f')
text('Plus', 473.2, 301.4, 9.2, 19.4, font="Georgia,'Times New Roman',serif", anchor='start', font_style='italic')
text('OSCILLOSCOPE', 499.7, 308, 8.3, 60.6, anchor='start')
UV = [(175,203),(530,190),(557,152),(575,185),(612,325),(722,105),(740,100),(752,238),(790,222),(1020,228),(790,242),(748,278),(730,160),(628,385),(600,402),(540,215),(175,208)]
poly([(567.4 + (x - 95) / 17.5, 311 + (y - 395) / 17.5) for x, y in UV], fill='#2b62b4', stroke='#2b62b4', stroke_width=.25, stroke_linejoin='round')
SCRIPT = "'Bradley Hand','Segoe Script','Comic Sans MS',cursive"
text('Ultra', 567.4, 311.1, 12, 25.4, font=SCRIPT, weight=700, anchor='start', font_style='italic')
text('ision', 601, 311.1, 12, 23, font=SCRIPT, weight=700, anchor='start', font_style='italic')
text('4Channel', 635, 302, 6, 29.4, anchor='start')
text('100MHz  1GSa/s', 634.4, 311, 6, 48.6, anchor='start')

# LCD
rect(249, 325, 614, 352, 9, fill='#cfc9c3', stroke='#b9b3ac', stroke_width=1)
rect(257, 331, 598, 340, 5, fill='#0b0c0e')

# soft keys
def rpath(points, r, closed=True):
    """Path through the given corners, each rounded with radius r."""
    d = []; n = len(points)
    def toward(a, b):
        L = math.hypot(b[0]-a[0], b[1]-a[1]) or 1; k = min(r, L/2) / L; return (a[0] + (b[0]-a[0])*k, a[1] + (b[1]-a[1])*k)
    for i in range(n):
        p1 = points[i]
        if not closed and i in (0, n-1):
            d.append(('M' if i == 0 else 'L') + f' {p1[0]:.1f} {p1[1]:.1f}'); continue
        s0, s1 = toward(p1, points[i-1]), toward(p1, points[(i+1) % n])
        d.append(('M' if i == 0 else 'L') + f' {s0[0]:.1f} {s0[1]:.1f} Q {p1[0]:.1f} {p1[1]:.1f} {s1[0]:.1f} {s1[1]:.1f}')
    return ' '.join(d) + (' Z' if closed else '')
def outline(points, r=5, closed=True, fill='none'):
    path(rpath(points, r, closed), fill=fill, stroke=LINE, stroke_width=2.2, stroke_linejoin='round', stroke_linecap='round')

def softkey(cx, cy, h, right, light=False, label=None, glyph=None):
    s = 1 if right else -1; hh = h / 2; c = min(9, hh - 2)
    def shape(g):
        return [(cx - s*(22+g), cy - hh - g), (cx + s*(13+g*.6), cy - hh - g), (cx + s*(23+g), cy - hh + c), (cx + s*(23+g), cy + hh - c), (cx + s*(13+g*.6), cy + hh + g), (cx - s*(22+g), cy + hh + g)]
    poly(shape(3.2), fill='#d5d1cb', stroke='#c2bdb6', stroke_width=.8, stroke_linejoin='round')
    poly(shape(0), fill='url(#gKeyL)' if light else 'url(#gKey)', stroke='#3f5560' if not light else '#6f8d9d', stroke_width=1.1, stroke_linejoin='round')
    if label: text(label, cx - s*1, cy + 2.9, 7.6, 25, weight=500)
    if glyph == 'up': poly([(cx-7, cy+4), (cx+7, cy+4), (cx, cy-4.5)], fill='none', stroke=INK, stroke_width=1.3, stroke_linejoin='round')
    if glyph == 'down': poly([(cx-7, cy-4), (cx+7, cy-4), (cx, cy+4.5)], fill='none', stroke=INK, stroke_width=1.3, stroke_linejoin='round')
softkey(218, 341, 28, True, True, 'MENU')
for y in (385, 430, 475, 518, 562, 606):
    softkey(218, y, 34, True); path(f'M 244.5 {y} H 249', stroke='#b7b1aa', stroke_width=1, fill='none')
softkey(218, 648, 24, True, True, glyph='up'); softkey(218, 677, 24, True, True, glyph='down')
softkey(904, 341, 28, False, True, glyph='up')
for y in (385, 430, 475, 518, 562, 606):
    softkey(904, y, 34, False); path(f'M 863 {y} H 877.5', stroke='#b7b1aa', stroke_width=1, fill='none')
softkey(904, 648, 28, False, True, glyph='down')

# ---- right control panel ----------------------------------------------------
path('M 951 337 H 1196 Q 1206 337 1213 344 L 1217 348 Q 1222 352 1232 352 H 1290 Q 1309 352 1309 371 V 668 Q 1309 690 1287 690 H 955 Q 934 690 934 669 V 354 Q 934 337 951 337 Z', fill=PANEL, stroke='#d3cec8', stroke_width=1.2)

def topbtn(cx, cy, label, grey=False, two=None):
    p = [(cx-19, cy-16), (cx+31, cy-16), (cx+31, cy+16), (cx-23, cy+16), (cx-31, cy+8), (cx-31, cy-4)]
    poly([(x+1.2, y+1.6) for x, y in p], fill='#b8b3ad', stroke='#b8b3ad', stroke_width=2, stroke_linejoin='round')
    poly(p, fill='url(#gGrey)' if grey else 'url(#gFace)', stroke='#2b2b2d', stroke_width=1.5, stroke_linejoin='round')
    if two:
        text(two[0], cx+3, cy-1.5, 8.6, 24, weight=500); path(f'M {cx-11} {cy+.4} H {cx+17}', stroke=INK, stroke_width=.9)
        text(two[1], cx+3, cy+8.6, 8.6, 27, weight=500)
    else: text(label, cx+3, cy+3.2, 9.2, len(label)*6.3, weight=500)
topbtn(1010, 322, 'CLEAR'); topbtn(1083, 322, 'AUTO'); topbtn(1157, 322, '', True, ('RUN', 'STOP')); topbtn(1233, 322, 'SINGLE', True)

def hexbtn(cx, cy, w, h, label, face='url(#gFace)', size=8.3, font=HUM, weight=600, tw=None, tip=4.5):
    p = [(cx-w/2+tip, cy-h/2), (cx+w/2-tip, cy-h/2), (cx+w/2, cy), (cx+w/2-tip, cy+h/2), (cx-w/2+tip, cy+h/2), (cx-w/2, cy)]
    poly(p, fill=face, stroke='#2b2b2d', stroke_width=1.5, stroke_linejoin='round')
    if label: text(label, cx, cy + size*0.36, size, tw, font=font, weight=weight)

def knob(cx, cy, r):
    # fluted skirt (scalloped outline) with a flat round cap
    circ(cx+1.5, cy+3, r+2.5, fill='#8d8780', opacity=.35, filter='url(#soft)')
    lobes = 8 if r < 26 else 10; pts_ = []
    for i in range(180):
        t = 2*math.pi*i/180; rr = r * (1 - .045 * (1 - math.cos(lobes*t)) / 2)
        pts_.append((cx + rr*math.cos(t), cy + rr*math.sin(t)))
    poly(pts_, fill='url(#gKnob)', stroke='#b7b2ab', stroke_width=.9, stroke_linejoin='round')
    circ(cx, cy, r*.84, fill='none', stroke='#d9d5cf', stroke_width=.8)
    circ(cx, cy, r*.60, fill='url(#gCap)', stroke='#cfcbc5', stroke_width=.9)

def pushicon(cx, cy, label=None, italic=False):
    # as printed on the panel: a pointing hand, a block arrow, and a fluted knob seen from the side
    path(f'M {cx+7.4} {cy-15.8} L {cx-3} {cy-10.9} Q {cx-5.6} {cy-9.6} {cx-4.6} {cy-8} Q {cx-3.6} {cy-6.7} {cx-1.2} {cy-7} L {cx+8.4} {cy-9.2}'
         f' M {cx-2.4} {cy-9.9} Q {cx-.4} {cy-8.7} {cx+1.6} {cy-9.5}', stroke=INK, stroke_width=1.1, stroke_linecap='round', stroke_linejoin='round', fill='none')
    poly([(cx-2.2, cy-5.4), (cx+2.2, cy-5.4), (cx+2.2, cy-3.2), (cx+4.4, cy-3.2), (cx, cy+.5), (cx-4.4, cy-3.2), (cx-2.2, cy-3.2)], fill=INK, stroke=INK, stroke_width=.3, stroke_linejoin='round')
    poly([(cx-4.3, cy+1.6), (cx+4.3, cy+1.6), (cx+6, cy+6.3), (cx+6.7, cy+6.3), (cx+6.7, cy+7.9), (cx-6.7, cy+7.9), (cx-6.7, cy+6.3), (cx-6, cy+6.3)],
         fill='none', stroke=INK, stroke_width=.95, stroke_linejoin='round')
    path(f'M {cx-6} {cy+6.3} H {cx+6}', stroke=INK, stroke_width=.8, fill='none')
    for dx, lean in ((-2.6, -.5), (0, 0), (2.6, .5)):
        path(f'M {cx+dx-.9} {cy+1.9} L {cx+dx-.9+lean} {cy+4.4} Q {cx+dx+lean} {cy+5.6} {cx+dx+.9+lean} {cy+4.4} L {cx+dx+.9} {cy+1.9}', stroke=INK, stroke_width=.7, stroke_linejoin='round', fill='none')
    if label: text(label, cx, cy+13.6, 5.4, font=HUM, weight=700)

def updown(cx, cy, s=3.4):
    poly([(cx-s, cy-.9), (cx+s, cy-.9), (cx, cy-s*1.5)], fill='none', stroke=INK, stroke_width=.9, stroke_linejoin='round')
    poly([(cx-s, cy+.9), (cx+s, cy+.9), (cx, cy+s*1.5)], fill='none', stroke=INK, stroke_width=.9, stroke_linejoin='round')

def lr_label(cx, cy, label, w):
    text(label, cx, cy+2.4, 6.6, w, font=HUM, weight=700)
    poly([(cx-w/2-1.5, cy-3.2), (cx-w/2-1.5, cy+3.2), (cx-w/2-7, cy)], fill='none', stroke=INK, stroke_width=.9, stroke_linejoin='round')
    poly([(cx+w/2+1.5, cy-3.2), (cx+w/2+1.5, cy+3.2), (cx+w/2+7, cy)], fill='none', stroke=INK, stroke_width=.9, stroke_linejoin='round')

def arc_arrow(cx, cy, r, a0, a1, w=2.0, head=8.4, hw=5.0, fill='#4f5356'):
    """Tapered arrow along a circle around (cx, cy), from angle a0 to a1 (degrees, y down)."""
    n = 14; sgn = 1 if a1 > a0 else -1
    body_end = a1 - sgn * math.degrees(head * .8 / r)
    outer, inner = [], []
    for i in range(n + 1):
        t = i / n; th = math.radians(a0 + (body_end + sgn * math.degrees(2.6 / r) - a0) * t); hwid = .25 + (w - .25) * t
        outer.append((cx + (r + hwid) * math.cos(th), cy + (r + hwid) * math.sin(th)))
        inner.append((cx + (r - hwid) * math.cos(th), cy + (r - hwid) * math.sin(th)))
    poly(outer + inner[::-1], fill=fill)
    thb, th1 = math.radians(body_end), math.radians(a1 + sgn * math.degrees(head * .2 / r))
    bx, by = cx + r * math.cos(thb), cy + r * math.sin(thb)
    tx, ty = -math.sin(thb) * sgn, math.cos(thb) * sgn                      # travel direction
    tip = (bx + tx * head, by + ty * head)
    poly([tip, (bx + math.cos(thb) * hw - tx * 1.6, by + math.sin(thb) * hw - ty * 1.6), (bx + tx * 1.5, by + ty * 1.5),
          (bx - math.cos(thb) * hw - tx * 1.6, by - math.sin(thb) * hw - ty * 1.6)], fill=fill, stroke=fill, stroke_width=.4, stroke_linejoin='round')

# intensity
path('M 965.6 354.3 A 5 5 0 1 1 958.6 353.2', stroke=INK, stroke_width=1.3, fill='none', stroke_linecap='round')
poly([(955.4, 352.2), (960.2, 350.4), (959.6, 355.6)], fill=INK)
text('Intensity', 955, 376.6, 6.6, 30, font=HUM, weight=600, fill='#5a5d60')
pushicon(948, 395)
knob(988, 400, 22)

# MENU group: the outline steps in below the grey tab
poly([(1211, 361.6), (1226.4, 361.6), (1226.4, 408), (1214.6, 415.4), (1211, 412)], fill=TAB)
outline([(1037.1, 360.6), (1227.5, 360.6), (1227.5, 407.7), (1214.6, 415.4), (1214.6, 437), (1037.1, 437)], 6)
text('MENU', 1213, 383.2, 12.6, 35.6, fill='#f4f3f0', rot=90, weight=300)
for (cx, cy), lab in zip([(1071.4, 381.3), (1127.6, 381.3), (1183.7, 381.3), (1071.4, 418.5), (1127.6, 418.5), (1183.7, 418.5)], ['Measure', 'Acquire', 'Storage', 'Cursor', 'Display', 'Utility']):
    hexbtn(cx, cy, 43.3, 25, lab, tw={'Measure': 31, 'Acquire': 30, 'Storage': 30, 'Cursor': 26, 'Display': 28, 'Utility': 25}[lab], tip=3)

# Help / print: wider on the right, stepped in on the left
outline([(1234.2, 364.4), (1254, 364.4), (1263.7, 356.3), (1295, 356.3), (1295, 439.4), (1263.7, 439.4), (1253, 431.7), (1234.2, 431.7)], 5)
poly([(1265.2, 365.8), (1284.8, 365.8), (1288.7, 384.4), (1284.2, 394.6), (1243.5, 394.6), (1241, 384.4), (1244, 373.2), (1255.1, 373.2)], fill='url(#gGreen)', stroke='#26320f', stroke_width=1.5, stroke_linejoin='round')
text('Help', 1268.5, 386.2, 11.5, 24, font=HUM, weight=600)
poly([(1243.5, 406.2), (1284.2, 406.2), (1288.7, 417), (1284.8, 435.6), (1265.2, 435.6), (1255.1, 428.3), (1244, 428.3), (1241, 417)], fill='url(#gGreen)', stroke='#26320f', stroke_width=1.5, stroke_linejoin='round')
def PR(x, y): return (1272.2 + (x - 585) / 14.9, 418 + (y - 272) / 14.9)       # printer icon, traced from the close-up photo
def pl(points, close=False, **k):
    q = [PR(*pt) for pt in points]
    path('M ' + ' L '.join(f'{x:.2f} {y:.2f}' for x, y in q) + (' Z' if close else ''), stroke='#1c2a10', stroke_width=.85, fill=k.get('fill', 'none'), stroke_linejoin='round', stroke_linecap='round')
pl([(558, 165), (680, 165), (660, 250), (535, 250)], True)                      # sheet in the feeder
pl([(580, 193), (654, 193)]); pl([(570, 224), (646, 224)])
pl([(535, 250), (508, 232), (490, 272)]); pl([(660, 250), (690, 224), (690, 306), (660, 345)])
pl([(487, 272), (660, 272), (660, 345), (487, 345)], True); pl([(487, 300), (660, 300)]); pl([(660, 272), (690, 240)])
pl([(512, 345), (512, 386), (650, 386), (662, 345)]); pl([(512, 366), (656, 366)])

# VERTICAL: open at the bottom-left where the Source key sits; the grey tab hangs outside the outline
poly([(1107.5, 594.5), (1122, 582.5), (1123.6, 584), (1123.6, 651), (1107.5, 668)], fill=TAB)
outline([(1001.5, 671), (1106.7, 671), (1106.7, 593.6), (1125, 576.5), (1125, 526.3), (1099.4, 497.5), (1099.4, 450.3), (1025.3, 450.3), (1006, 439.8), (940.3, 439.8), (940.3, 657), (946.5, 663)], 6, closed=False)
text('VERTICAL', 1110.2, 621, 10.6, 51, fill='#f4f3f0', rot=90, weight=300)
RING = {'CH1': '#e3c81f', 'CH2': '#76c4d0', 'CH3': '#e37fb1', 'CH4': '#2261b5', 'LA': '#c8c7c3', 'Source': '#c8c7c3'}
for lab, cx, cy in [('CH1', 972.6, 466.3), ('CH2', 972.6, 505.8), ('CH3', 972.6, 544.7), ('CH4', 972.6, 584), ('LA', 973, 623), ('Source', 973, 662.5)]:
    w, h, t = 54.8, 34.6, 5.5
    poly([(cx-w/2+t, cy-h/2), (cx+w/2-t, cy-h/2), (cx+w/2, cy), (cx+w/2-t, cy+h/2), (cx-w/2+t, cy+h/2), (cx-w/2, cy)], fill=RING[lab], stroke=RING[lab], stroke_width=1.5, stroke_linejoin='round')
    if lab == 'Source': hexbtn(cx, cy, 43.9, 26.9, lab, face='#dfe0db', size=8.6, tw=29, tip=3.5)
    elif lab == 'LA': hexbtn(cx, cy, 43.9, 26.9, 'L A', face='#dfe0db', size=11.5, font=SANS, weight=400, tw=20, tip=3.5)
    else: hexbtn(cx, cy, 43.9, 26.9, lab, face='#dfe0db', size=11.5, font=SANS, weight=400, tw=25, tip=3.5)
pushicon(1009, 488, 'Zero'); knob(1049.4, 485, 20)
updown(1086, 469.6); text('POSITION', 1086, 494.5, 6.3, 30, font=HUM, weight=700, rot=90)
poly([(1011, 529.8), (1115.7, 529.8), (1121, 547.7), (1115.7, 565.7), (1011, 565.7), (1005.5, 547.7)], fill='#bfbcb7', stroke='#bfbcb7', stroke_width=1.5, stroke_linejoin='round')
hexbtn(1032, 549.9, 43, 26.7, 'MATH', face='#dedfd9', size=9.4, font=SANS, weight=400, tw=28, tip=3.5)
hexbtn(1092.2, 549.9, 43, 26.7, 'REF', face='#dedfd9', size=9.4, font=SANS, weight=400, tw=20, tip=3.5)
pushicon(1091.7, 587, 'Vernier')
knob(1049.4, 628.2, 30)
arc_arrow(1049.4, 628.2, 40.5, 206, 175); arc_arrow(1049.4, 628.2, 40.5, -26, 5)
updown(1096.5, 636.3); text('SCALE', 1096.5, 656, 6.3, 20, font=HUM, weight=700, rot=90)

# HORIZONTAL: the outline runs round the outside of the grey tab (top band and left strip)
poly([(1118.7, 446), (1123, 441.7), (1186, 441.7), (1198.5, 453.2), (1200, 454.8), (1137.9, 454.8), (1137.9, 518.6), (1120.6, 493.6), (1118.7, 490)], fill=TAB)
outline([(1118.7, 441.7), (1186, 441.7), (1198.5, 454.2), (1210, 454.2), (1210, 586), (1217.7, 595.5), (1217.7, 655), (1206, 667.7), (1206, 679.8), (1140.8, 679.8), (1140.8, 665.7),
         (1125.4, 649.4), (1125.4, 604), (1137.9, 591.7), (1137.9, 518.6), (1118.7, 491)], 4)
text('HORIZONTAL', 1155.2, 451.4, 8.2, 59.6, fill='#f4f3f0', weight=300)
pushicon(1128.5, 478.5, 'Zero'); knob(1176.3, 485, 20)
arc_arrow(1173.3, 485, 32.5, 171, 133); arc_arrow(1173.3, 485, 32.5, 9, 47)
lr_label(1171.9, 517.3, 'POSITION', 28.8)
hexbtn(1172.7, 549.4, 43.8, 26.9, 'MENU', size=9.8, font=SANS, weight=500, tw=29, tip=3.5)
knob(1176.3, 628.2, 30)
arc_arrow(1173, 628.2, 41, 167, 140); arc_arrow(1173, 628.2, 41, 13, 40)
lr_label(1173, 671.5, 'SCALE', 21)

# TRIGGER: grey only beside the pinch at MODE (upper right) and in the tab below
poly([(1304, 471), (1292.8, 485), (1292.8, 518.6), (1300.2, 534), (1300.2, 549.4), (1296, 560), (1304, 560)], fill=TAB)
outline([(1224.2, 439.4), (1248.2, 439.4), (1256.9, 445.2), (1304, 445.2), (1304, 473.4), (1292.8, 485), (1292.8, 518.6), (1300.2, 534), (1300.2, 549.4), (1293.4, 566.7), (1293.4, 657),
         (1281, 668.6), (1267.5, 688.8), (1212.7, 688.8), (1212.7, 671.5), (1234.8, 645.5), (1234.8, 588), (1215.9, 559), (1215.9, 490), (1221.9, 471.5), (1221.9, 439.4)], 4, fill=PANEL)
poly([(1217.5, 669.4), (1279.6, 669.4), (1267, 687.6), (1214, 687.6), (1214, 672.6)], fill=TAB)
text('TRIGGER', 1239.6, 683.8, 11.2, 42.3, fill='#f4f3f0', weight=300)
for lx in (1232.8, 1257.1, 1283):      # sweep-mode lamps (the page lights the active one)
    rect(lx, 451.8, 14, 6.5, 1.5, fill='#dfe3d2', stroke='#cfd3c2', stroke_width=.6)
text('Auto', 1239.8, 470, 6.2, 14); text('Normal', 1264.1, 470, 6.2, 22.2); text('Single', 1290, 470, 6.2, 19)
hexbtn(1264.6, 494, 44.2, 27.5, 'MODE', size=9.8, font=SANS, weight=500, tw=30, tip=3.5)
updown(1254.4, 514.4, 2.9); text('LEVEL', 1269.6, 516.8, 6.6, 19, font=HUM, weight=700)
pushicon(1227, 544.5, 'Zero'); knob(1271.8, 552.5, 20)
hexbtn(1264.6, 605.8, 44.2, 27.5, 'MENU', size=9.8, font=SANS, weight=500, tw=29, tip=3.5)
hexbtn(1264.6, 647.8, 44.2, 27.5, 'FORCE', size=9.8, font=SANS, weight=500, tw=32, tip=3.5)

# ---- BNC row ------------------------------------------------------------------
path('M 697 732 L 752 688.5 Q 756 686 762 686 H 931 V 700 H 1250 Q 1262 700 1262 712 V 801 Q 1262 815 1248 815 H 772 Z', fill='#e8e5e1', stroke='#cdc8c2', stroke_width=1.1, stroke_linejoin='round')
poly([(738.6, 778), (1262, 778), (1262, 801), (1258, 811), (1248, 815), (772, 815)], fill='#c3c0bb')
poly([(699, 734.2), (724.7, 735.6), (758, 766), (770.6, 766), (770.6, 778), (738.6, 778)], fill='#d6d3ce')
poly([(724.7, 735.6), (749.7, 735.6), (770.6, 753.6), (770.6, 766), (758, 766)], fill='#626262')
text('All Inputs 1M\u03a9//13pF 300V RMS   CAT I', 768, 693.5, 6.3, 129, anchor='start', weight=700)
poly([(900.5, 696.5), (915.5, 696.5), (908, 683)], fill='#f2c81e', stroke=INK, stroke_width=1.1, stroke_linejoin='round'); text('!', 908, 694.8, 9, weight=700)
TAG = ['#e2c230', '#76c4d0', '#e79ac6', '#2261b5']
def rounded(points, r):
    """Closed path through polygon corners, each rounded with radius r."""
    d = []; n = len(points)
    for i in range(n):
        p0, p1, p2 = points[i-1], points[i], points[(i+1) % n]
        def toward(a, b):
            L = math.hypot(b[0]-a[0], b[1]-a[1]); k = min(r, L/2) / L; return (a[0] + (b[0]-a[0])*k, a[1] + (b[1]-a[1])*k)
        s0, s1 = toward(p1, p0), toward(p1, p2)
        d.append(('M' if i == 0 else 'L') + f' {s0[0]:.1f} {s0[1]:.1f} Q {p1[0]:.1f} {p1[1]:.1f} {s1[0]:.1f} {s1[1]:.1f}')
    return ' '.join(d) + ' Z'
for i, cx in enumerate((819, 945, 1071, 1197)):
    cy = 748
    poly([(cx-56.2, cy-40.2), (cx-43, cy-43.5), (cx-36, cy-44), (cx-44, cy-6), (cx-50, cy-8.3), (cx-61, cy-29)], fill=TAG[i], stroke=TAG[i], stroke_width=1, stroke_linejoin='round')
    text(f'CH{i+1}', cx-49.8, cy-17.6, 8.6, 17, rot=-79, anchor='start', fill='#1d1d1f' if i < 3 else '#f3f3f3', weight=500)
    pad = [(cx-43, cy-46), (cx+43, cy-46), (cx+50.5, cy+15), (cx+38, cy+49), (cx-38, cy+49), (cx-50.5, cy+15)]
    path(rounded([(x+1.2, y+2.2) for x, y in pad], 13), fill='#a8a39c', opacity=.35, filter='url(#soft)')
    path(rounded(pad, 13), fill='url(#gPad)', stroke='#cdc8c2', stroke_width=1.1)
    circ(cx+1.5, cy+3.5, 20, fill='#6f6a64', opacity=.38, filter='url(#soft)')
    rect(cx-4.2, cy-22.2, 8.4, 5.5, 1, fill='#d9d9d9', stroke='#4a4a4c', stroke_width=1)
    rect(cx-4.2, cy+16.7, 8.4, 5.5, 1, fill='#d9d9d9', stroke='#4a4a4c', stroke_width=1)
    circ(cx, cy, 18.5, fill='url(#gBnc)', stroke='#4f4f4f', stroke_width=1.1)
    circ(cx, cy, 14.6, fill='none', stroke='#f4f4f4', stroke_width=1.1, opacity=.8)
    circ(cx, cy, 12.6, fill='#6f6f6f', stroke='#3c3c3c', stroke_width=1.2)
    circ(cx, cy, 8.4, fill='#fbfbf9', stroke='#b3b3b3', stroke_width=.8)
    circ(cx, cy, 2.6, fill='#c9a23a', stroke='#8f6f1c', stroke_width=.7)
# probe compensation: blue strip with the square-wave and ground symbols, then the moulded pocket with the two contacts
path('M 1322 642 V 656 L 1272 706 Q 1265 713 1265 722 V 779 L 1255 769 V 718 Q 1255 708 1262 701 L 1321 642 Z', fill='#6fb9d6')
SYM = '#1f3a4d'
# test-signal symbol: a vertical line with two slanted flags
path('M 1262 717.5 L 1262.4 740.3 M 1261.7 721.7 L 1257.8 725.4 L 1257.7 731.8 L 1261.8 728.1 M 1261.9 730.3 L 1257.9 734.1 L 1257.9 740.1 L 1262 736.4',
     stroke=SYM, stroke_width=.95, fill='none', stroke_linejoin='round', stroke_linecap='round')
# ground terminal: a small post on a bar, with three slanted strokes beneath
path('M 1259.2 756.8 V 751 H 1262.5 V 756.8 M 1260.8 753.2 V 758.4 M 1257.3 757 H 1264.3 M 1259.3 758.6 L 1258.1 761.3 M 1261.5 758.6 L 1260.3 761.5 M 1263.7 758.6 L 1262.4 761.5',
     stroke=SYM, stroke_width=.95, fill='none', stroke_linejoin='round', stroke_linecap='round')
# pocket: sloping top, bevelled left and bottom walls, flat back wall
path('M 1277.5 711 L 1317 692 V 797 H 1277.5 Z', fill='#dedad5', stroke='#c9c4be', stroke_width=.9, stroke_linejoin='round')
poly([(1277.5, 711), (1317, 692), (1317, 713), (1285, 713)], fill='#e9e6e2')
poly([(1277.5, 711), (1285, 713), (1285, 790), (1277.5, 797)], fill='#d3cfc9')
poly([(1277.5, 797), (1285, 790), (1317, 790), (1317, 797)], fill='#f1eeeb')
rect(1285, 713, 32, 77, 0, fill='#ebe8e4')
path('M 1285 713 V 790 H 1317', stroke='#c4bfb8', stroke_width=.7, fill='none')
rect(1291.6, 724.5, 6.6, 60, .6, fill='#1c1c1e')
def contact(x, y, w, h):
    # a metal strip bent into a rounded rectangular loop: thick left wall, hollow middle running into the slot
    rect(x, y, w, h, 2.6, fill='url(#gBnc)', stroke='#5e5e60', stroke_width=.7)
    rect(x+3, y+2.7, w-1.6, h-5.4, 1.3, fill='#1c1c1e')
    path(f'M {x+1.1} {y+3.4} V {y+h-3.4}', stroke='#ffffff', stroke_width=.8, stroke_linecap='round', opacity=.9)
contact(1288.4, 727.4, 9, 25.8); contact(1289.2, 756, 8.6, 26.2)

# ---- lower left -----------------------------------------------------------------
path('M 222 725 H 595 Q 604 725 609 733 L 646.7 793 V 801 H 216.4 V 731 Q 216.4 725 222 725 Z', fill='#d9d3cd', stroke='#cbc5be', stroke_width=1, stroke_linejoin='round')
path('M 291.5 741.3 H 600 L 641.5 796.5', fill='none', stroke='#c6c0b9', stroke_width=.9, stroke_linejoin='round')
path('M 652 786 L 669 808.6', fill='none', stroke='#cfc9c2', stroke_width=.9, stroke_linecap='round')
rect(232.2, 740.6, 57.6, 39.4, 4, fill='#e6e2db', stroke='#3b3b3d', stroke_width=1.6)
rect(236, 744, 50, 32.6, 2.5, fill='none', stroke='#cfcac3', stroke_width=.8)
path('M 256.2 757.6 A 6.4 6.4 0 1 0 264.8 757.6 M 260.5 753.6 V 762', stroke='#a7a29a', stroke_width=1.3, fill='none', stroke_linecap='round')
rect(305.3, 746.5, 20, 47.6, 1.5, fill='#2c2c2e', stroke='#8e8982', stroke_width=1.1); rect(315.7, 749.4, 7.4, 41.6, 1, fill='#e3e3e1')
USBC = '#bdb7af'      # the standard USB trident: arrow tip, round base, one branch ending in a dot, the other in a square
path('M 338 775 V 762.6 M 338 772 L 334.6 768.6 V 766.4 M 338 769.6 L 341.4 766.2 V 764.6', stroke=USBC, stroke_width=.9, fill='none', stroke_linejoin='round', stroke_linecap='round')
poly([(338, 759.4), (339.9, 763), (336.1, 763)], fill=USBC, stroke=USBC, stroke_width=.4, stroke_linejoin='round')
circ(338, 775.6, 1.6, fill=USBC); circ(334.6, 765.5, 1.25, fill=USBC); rect(340.2, 762.3, 2.4, 2.4, .2, fill=USBC)
rect(384, 755, 185, 31, 3, fill='#ece9e5', stroke='#bdb7b0', stroke_width=1)
poly([(398.4, 763), (555.5, 763), (560.8, 781), (392.3, 781)], fill='#1b1b1d', stroke='#3d3e40', stroke_width=1.6, stroke_linejoin='round')
path('M 400 768 H 554 M 398 776 H 556', stroke='#8a8a8a', stroke_width=3, stroke_dasharray='1.4 2.2')
text('LOGIC', 610, 779, 6.2, 22, fill='#c6c0b8', weight=700); text('D0-D15', 610, 787.5, 6.2, 24, fill='#c6c0b8', weight=700)
a('</svg>')
open(sys.argv[1] if len(sys.argv) > 1 else str(__import__("pathlib").Path(__file__).with_name("scope-front.svg")), 'w').write('\n'.join(o))
