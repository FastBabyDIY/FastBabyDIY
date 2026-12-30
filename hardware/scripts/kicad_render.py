"""Dibuja el .kicad_sch generado (geometría exacta) en PDF/SVG/PNG con aspecto KiCad."""
import json, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
from kicad_gen import SYMS, SYM_OF, pin_layout, TWO_PINS
from netlist import NETS, COLORS, COMP

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'kicad')
G = json.load(open(os.path.join(OUT, '_geom.json')))
SYM = '#840000'; FILL = '#FFFFC2'; PINT = '#008484'; REF = '#006464'; WIRE = '#008400'; LAB = '#000000'
W, H = 420, 297
fig = plt.figure(figsize=(W / 25.4, H / 25.4))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis('off')
netc = {n: COLORS[t] for n, (_, t) in NETS.items()}

def T(x, y, s, size=1.27, color=LAB, ha='left', va='baseline', rot=0, **kw):
    ax.text(x, y, s, fontsize=size * 2.6, color=color, ha=ha, va=va, rotation=rot, family='DejaVu Sans', **kw)

# frame + grid refs
ax.add_patch(Rectangle((10, 10), W - 20, H - 20, fill=False, ec=SYM, lw=0.8))
ax.add_patch(Rectangle((12, 12), W - 24, H - 24, fill=False, ec=SYM, lw=0.5))
for i in range(8):
    x = 12 + (i + 0.5) * (W - 24) / 8
    T(x, 11.5, str(i + 1), 1.0, SYM, 'center', 'center'); T(x, H - 10.6, str(i + 1), 1.0, SYM, 'center', 'center')
for i, r in enumerate('ABCDEF'):
    y = 12 + (i + 0.5) * (H - 24) / 6
    T(11, y, r, 1.0, SYM, 'center', 'center'); T(W - 11, y, r, 1.0, SYM, 'center', 'center')
# title block
tb = (W - 12 - 110, H - 12 - 32)
ax.add_patch(Rectangle(tb, 110, 32, fill=False, ec=SYM, lw=0.6))
for dy in (8, 16, 24):
    ax.plot([tb[0], tb[0] + 110], [tb[1] + dy, tb[1] + dy], color=SYM, lw=0.4)
T(tb[0] + 2, tb[1] + 5.5, 'Sheet: /   File: FB_N06.kicad_sch', 1.1)
T(tb[0] + 2, tb[1] + 13.5, 'Title: FastBabyDIY · Nivel 06 · Alimentación y revisión final', 1.25, weight='bold')
T(tb[0] + 2, tb[1] + 21.5, 'Size: A3   Date: 2026-12-03   Rev: 0.1 (conceptual)   KiCad 7/8', 1.1)
T(tb[0] + 2, tb[1] + 29.5, 'UCLM · Escuela Politécnica de Cuenca · CERN-OHL-S-2.0   Id: 1/1', 1.1)

# wires (coloured by function, like KiCad wire colour overrides)
for x1, y1, x2, y2, net in G['wires']:
    ax.plot([x1, x2], [y1, y2], color=netc.get(net, WIRE), lw=1.3, solid_capstyle='round', zorder=3)

# symbols
for ref, sym, x, y, val in G['syms']:
    s = SYMS[sym]
    lay = pin_layout(sym)
    if 'box' in s:
        hw, hh = s['box']
        ax.add_patch(Rectangle((x - hw, y - hh), 2 * hw, 2 * hh, fc=FILL, ec=SYM, lw=1.0, zorder=2))
        T(x - hw, y - hh - 1.27, ref, 1.27, REF)
        T(x - hw, y + hh + 2.54, val, 1.27, REF)
        for num, (px, py, ang, ln, nm, et) in lay.items():
            cx, cy = x + px, y - py
            d = {0: (1, 0), 180: (-1, 0), 270: (0, 1), 90: (0, -1)}[ang]
            ex, ey = cx + d[0] * ln, cy + d[1] * ln
            ax.plot([cx, ex], [cy, ey], color=SYM, lw=1.0, zorder=4)
            if ang == 0:
                T(ex + 1.0, ey, nm, 1.15, PINT, 'left', 'center')
            elif ang == 180:
                T(ex - 1.0, ey, nm, 1.15, PINT, 'right', 'center')
            elif ang == 270:
                T(ex, ey + 1.0, nm, 1.0, PINT, 'center', 'top', rot=90)
            else:
                T(ex, ey - 1.0, nm, 1.0, PINT, 'center', 'bottom', rot=90)
    else:
        t = s['two']
        ax.plot([x, x], [y - 3.81, y - 2.54], color=SYM, lw=1.0, zorder=4)
        ax.plot([x, x], [y + 2.54, y + 3.81], color=SYM, lw=1.0, zorder=4)
        if t == 'R':
            ax.add_patch(Rectangle((x - 1.016, y - 2.54), 2.032, 5.08, fill=False, ec=SYM, lw=1.0, zorder=4))
        elif t == 'F':
            ax.add_patch(Rectangle((x - 0.762, y - 2.54), 1.524, 5.08, fill=False, ec=SYM, lw=1.0, zorder=4))
            ax.plot([x, x], [y - 2.54, y + 2.54], color=SYM, lw=0.6, zorder=4)
        elif t == 'C':
            ax.plot([x - 2, x + 2], [y - 0.76, y - 0.76], color=SYM, lw=1.6, zorder=4)
            ax.plot([x - 2, x + 2], [y + 0.76, y + 0.76], color=SYM, lw=1.6, zorder=4)
            ax.plot([x, x], [y - 2.54, y - 0.76], color=SYM, lw=1.0); ax.plot([x, x], [y + 0.76, y + 2.54], color=SYM, lw=1.0)
        elif t == 'LED':
            ax.add_patch(Polygon([(x - 1.27, y - 1.27), (x + 1.27, y - 1.27), (x, y + 1.27)], closed=True, fill=False, ec=SYM, lw=1.0, zorder=4))
            ax.plot([x - 1.27, x + 1.27], [y + 1.27, y + 1.27], color=SYM, lw=1.0)
            ax.plot([x, x], [y - 2.54, y - 1.27], color=SYM, lw=1.0); ax.plot([x, x], [y + 1.27, y + 2.54], color=SYM, lw=1.0)
            for dy in (0, 1.0):
                ax.annotate('', (x + 3.2, y + 0.2 - dy), (x + 1.8, y - 1.0 - dy), arrowprops=dict(arrowstyle='->', color=SYM, lw=0.7))
        elif t == 'SW':
            ax.add_patch(Circle((x, y - 2.03), 0.5, fill=False, ec=SYM, lw=0.8, zorder=4))
            ax.add_patch(Circle((x, y + 2.03), 0.5, fill=False, ec=SYM, lw=0.8, zorder=4))
            ax.plot([x - 0.5, x - 1.6], [y + 1.5, y - 1.8], color=SYM, lw=1.0)
            if sym == 'SW_Push':
                ax.plot([x - 2.4, x - 2.4], [y - 1.0, y + 1.0], color=SYM, lw=1.0)
                ax.plot([x - 2.4, x - 1.1], [y, y], color=SYM, lw=0.8)
        elif t == 'M':
            ax.add_patch(Circle((x, y), 2.29, fc=FILL, ec=SYM, lw=1.0, zorder=4))
            T(x, y, 'M', 1.4, SYM, 'center', 'center')
            ax.plot([x, x], [y - 2.54, y - 2.29], color=SYM, lw=1.0); ax.plot([x, x], [y + 2.29, y + 2.54], color=SYM, lw=1.0)
        elif t == 'BAT':
            for dy, w, lw in ((-1.016, 2.3, 1.0), (0, 1.3, 1.8), (1.016, 2.3, 1.0)):
                ax.plot([x - w, x + w], [y + dy, y + dy], color=SYM, lw=lw)
            ax.plot([x, x], [y - 2.54, y - 1.016], color=SYM, lw=1.0); ax.plot([x, x], [y + 1.016, y + 2.54], color=SYM, lw=1.0)
            T(x + 1.4, y - 1.6, '+', 1.2, SYM)
        T(x + 2.54, y - 1.27, ref, 1.27, REF)
        T(x + 2.54, y + 1.27 + 0.8, val, 1.1, REF)
        if COMP[ref][3]:
            T(x + 2.54, y + 3.9, '(propuesto)', 1.0, '#C2185B')

# labels
for name, x, y, ang in G['labels']:
    c = netc.get(name, LAB)
    if ang == 180:
        T(x - 0.5, y - 0.5, name, 1.1, c, 'right')
    elif ang == 90:
        T(x - 0.5, y - 0.5, name, 1.1, c, 'left', 'bottom', rot=90)
    elif ang == 270:
        T(x - 0.5, y + 0.5, name, 1.1, c, 'right', 'bottom', rot=90)
    else:
        T(x + 0.5, y - 0.5, name, 1.1, c, 'left')
# power symbols
for name, x, y, kind in G['power']:
    if kind == 'up':
        c = netc[name]
        ax.plot([x, x], [y, y - 2.54], color=c, lw=1.0, zorder=5)
        ax.plot([x - 0.76, x, x + 0.76], [y - 1.27, y - 2.54, y - 1.27], color=c, lw=1.0, zorder=5)
        T(x, y - 3.2, name, 1.1, c, 'center')
    elif kind == 'gnd':
        ax.plot([x, x], [y, y + 1.27], color='#000', lw=1.0, zorder=5)
        ax.add_patch(Polygon([(x - 1.27, y + 1.27), (x + 1.27, y + 1.27), (x, y + 2.54)], closed=True, fill=False, ec='#000', lw=1.0, zorder=5))
    else:
        ax.plot([x, x], [y, y - 1.27], color=SYM, lw=1.0)
        ax.add_patch(Polygon([(x, y - 1.27), (x - 1.0, y - 1.9), (x, y - 2.54), (x + 1.0, y - 1.9)], closed=True, fill=False, ec=SYM, lw=1.0))
        T(x, y - 3.3, 'PWR_FLAG', 1.0, SYM, 'center')
# no-connects
for x, y in G['nc']:
    ax.plot([x - 0.8, x + 0.8], [y - 0.8, y + 0.8], color='#0000C8', lw=1.0)
    ax.plot([x - 0.8, x + 0.8], [y + 0.8, y - 0.8], color='#0000C8', lw=1.0)

# sheet texts
T(20.32, 25.4, 'FastBabyDIY · Nivel 06 · Alimentación y revisión final · esquema maestro', 1.5, LAB, weight='bold')
T(20.32, 30.48, 'Generado del netlist maestro. F1 y SW1 son propuestos (no estaban en el .fzz). Pines contrastados con firmware y montaje físico.', 1.25)
T(20.32, 35.56, 'Colores de cable: +12V rojo oscuro · +5V rojo · GND negro · analógica amarillo · digital verde · UART azul · PWM violeta · motor naranja', 1.25)
for x, y, t in [(25.4, 55.88, 'ALIMENTACIÓN'), (25.4, 111.76, 'MEDIDA DE BATERÍA Y AVISO'), (25.4, 180.34, 'BLUETOOTH'),
                (165.1, 228.6, 'PULSADORES (INPUT_PULLUP)'), (299.72, 50.8, 'MOTORES'), (299.72, 152.4, 'SENSORES DE DISTANCIA')]:
    T(x, y, t, 1.6, SYM, weight='bold')

for ext in ('pdf', 'svg'):
    fig.savefig(os.path.join(OUT, f'FB_N06.{ext}'))
fig.savefig(os.path.join(OUT, 'FB_N06.png'), dpi=110)
print('ok')
