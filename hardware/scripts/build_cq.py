import sys
sys.path.insert(0, '/home/claude/fc')
import cadquery as cq
from params import P, MOD, CANALES, PASOS, FIJ

L, A, E = P['largo'], P['ancho'], P['espesor']
H, W = P['pared_alto'], P['pared_esp']

# ---- Base + perimeter wall ----
base = cq.Workplane('XY').box(L, A, E, centered=False)
outer = cq.Workplane('XY').box(L, A, H, centered=False)
inner = cq.Workplane('XY').box(L - 2 * W, A - 2 * W, H, centered=False).translate((W, W, E))
bandeja = outer.cut(inner)

# lid bosses in corners
bosses = []
for (x, y) in [(W + P['boss_d'] / 2, W + P['boss_d'] / 2), (L - W - P['boss_d'] / 2, W + P['boss_d'] / 2),
               (W + P['boss_d'] / 2, A - W - P['boss_d'] / 2), (L - W - P['boss_d'] / 2, A - W - P['boss_d'] / 2)]:
    b = cq.Workplane('XY').circle(P['boss_d'] / 2).extrude(H).translate((x, y, 0))
    bandeja = bandeja.union(b)
    bosses.append((x, y))

# standoffs
for name, m in MOD.items():
    for (hx, hy) in m['holes']:
        s = cq.Workplane('XY').circle(P['sep_d'] / 2).extrude(P['sep_alto']).translate((m['x'] + hx, m['y'] + hy, E))
        bandeja = bandeja.union(s)
    if m.get('cradle'):
        # four L-shaped retainers around the HC-05
        g = 0.3  # holgura
        for (cx, cy) in [(m['x'] - 3 - g, m['y'] - 3 - g), (m['x'] + m['l'] + g, m['y'] - 3 - g),
                         (m['x'] - 3 - g, m['y'] + m['a'] + g), (m['x'] + m['l'] + g, m['y'] + m['a'] + g)]:
            r = cq.Workplane('XY').box(3, 3, 6, centered=False).translate((cx, cy, E))
            bandeja = bandeja.union(r)

# cable channels (two parallel low walls)
for (x, y, ln, o) in CANALES:
    for off in (0, P['canal_ancho'] + P['canal_esp']):
        if o == 'v':
            w = cq.Workplane('XY').box(P['canal_esp'], ln, P['canal_alto'], centered=False).translate((x + off, y, E))
        else:
            w = cq.Workplane('XY').box(ln, P['canal_esp'], P['canal_alto'], centered=False).translate((x, y + off, E))
        bandeja = bandeja.union(w)

# holes: standoff pilot holes through, lid boss holes, car fixing holes
for name, m in MOD.items():
    for (hx, hy) in m['holes']:
        bandeja = bandeja.cut(cq.Workplane('XY').circle(P['tal_d'] / 2).extrude(H).translate((m['x'] + hx, m['y'] + hy, -1)))
for (x, y) in bosses:
    bandeja = bandeja.cut(cq.Workplane('XY').circle(P['tal_d'] / 2).extrude(H).translate((x, y, E + 2)))
for (x, y) in FIJ:
    bandeja = bandeja.cut(cq.Workplane('XY').circle(P['fij_d'] / 2).extrude(E + 2).translate((x, y, -1)))

# cable passes (notches from the top of the wall)
pa, ph = P['paso_cable_a'], P['paso_cable_h']
for (side, pos) in PASOS:
    if side == 'izq':
        n = cq.Workplane('XY').box(W + 2, pa, ph + 1, centered=False).translate((-1, pos - pa / 2, H - ph))
    elif side == 'der':
        n = cq.Workplane('XY').box(W + 2, pa, ph + 1, centered=False).translate((L - W - 1, pos - pa / 2, H - ph))
    else:
        n = cq.Workplane('XY').box(pa, W + 2, ph + 1, centered=False).translate((pos - pa / 2, -1, H - ph))
    bandeja = bandeja.cut(n)

# ---- Lid ----
T = P['tapa_esp']
tapa = cq.Workplane('XY').box(L, A, T, centered=False).translate((0, 0, H))
for (x, y) in bosses:
    tapa = tapa.cut(cq.Workplane('XY').circle(3.4 / 2).extrude(T + 2).translate((x, y, H - 1)))
# ventilation slots above power zone and drivers
for i in range(6):
    y0 = 25 + i * 18
    tapa = tapa.cut(cq.Workplane('XY').box(P['ranura_l'], P['ranura_a'], T + 2, centered=False).translate((16, y0, H - 1)))
for i in range(4):
    y0 = 55 + i * 10
    tapa = tapa.cut(cq.Workplane('XY').box(P['ranura_l'], P['ranura_a'], T + 2, centered=False).translate((122, y0, H - 1)))

# ---- Module dummies ----
mods = {}
for name, m in MOD.items():
    z = E + (P['sep_alto'] if m['holes'] else 0)
    mods[name] = cq.Workplane('XY').box(m['l'], m['a'], m['h'], centered=False).translate((m['x'], m['y'], z))

out = '/home/claude/fc/out'
import os
os.makedirs(out, exist_ok=True)
cq.exporters.export(bandeja, f'{out}/FB_N06_bandeja.step')
cq.exporters.export(bandeja, f'{out}/FB_N06_bandeja.stl', tolerance=0.05, angularTolerance=0.1)
cq.exporters.export(tapa, f'{out}/FB_N06_tapa.step')
cq.exporters.export(tapa, f'{out}/FB_N06_tapa.stl', tolerance=0.05, angularTolerance=0.1)

asm = cq.Assembly(name='FB_N06_montaje')
asm.add(bandeja, name='Bandeja', color=cq.Color(0.82, 0.82, 0.80))
asm.add(tapa, name='Tapa', color=cq.Color(0.9, 0.9, 0.9, 0.35))
for name, w in mods.items():
    c = MOD[name]['color']
    asm.add(w, name=name, color=cq.Color(*c))
asm.save(f'{out}/FB_N06_montaje.step')

# interference check: modules vs bandeja and between modules
issues = []
names = list(mods)
for i, a in enumerate(names):
    va = mods[a].intersect(bandeja).val().Volume() if mods[a].intersect(bandeja).vals() else 0
    if va > 1e-3:
        issues.append(f'{a} ∩ bandeja = {va:.1f} mm3')
    for b in names[i + 1:]:
        it = mods[a].intersect(mods[b])
        v = it.val().Volume() if it.vals() else 0
        if v > 1e-3:
            issues.append(f'{a} ∩ {b} = {v:.1f} mm3')
print('interferencias:', issues or 'ninguna')
print('altura máx módulos:', max(E + (P['sep_alto'] if MOD[n]['holes'] else 0) + MOD[n]['h'] for n in MOD), 'pared', H)
bb = bandeja.val().BoundingBox()
print('bandeja bbox', round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1), 'vol', round(bandeja.val().Volume() / 1000, 1), 'cm3')
