"""Comprobación tipo ERC del esquema generado: reconstruye las redes desde la geometría
(puntos de pin, cables, etiquetas, símbolos de alimentación) y las compara con el netlist."""
import json, collections, os
from netlist import NETS, NC
from kicad_gen import SYMS, SYM_OF, pin_layout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = json.load(open(os.path.join(ROOT, 'kicad', '_geom.json')))
P = {}
def k(x, y): return (round(x, 3), round(y, 3))
def find(a):
    P.setdefault(a, a)
    while P[a] != a:
        P[a] = P[P[a]]; a = P[a]
    return a
def union(a, b): P[find(a)] = find(b)

errors, warns = [], []
segs = [(k(x1, y1), k(x2, y2)) for x1, y1, x2, y2, _ in G['wires']]
for a, b in segs:
    union(a, b)
# point-on-segment interior (KiCad connects these) -> report as potential short
pts = [k(p[2], p[3]) for p in G['pins']] + [k(l[1], l[2]) for l in G['labels']] + [k(p[1], p[2]) for p in G['power']]
pts += [a for s in segs for a in s]
def on_interior(p, a, b):
    (x, y), (x1, y1), (x2, y2) = p, a, b
    if p in (a, b): return False
    if x1 == x2 == x and min(y1, y2) < y < max(y1, y2): return True
    if y1 == y2 == y and min(x1, x2) < x < max(x1, x2): return True
    return False
for p in set(pts):
    for a, b in segs:
        if on_interior(p, a, b):
            errors.append(f'punto {p} toca el interior de un cable {a}-{b}')
            union(p, a)
# labels and power symbols join by name
byname = collections.defaultdict(list)
for name, x, y, _ in G['labels']:
    byname['L:' + name].append(k(x, y))
for name, x, y, kind in G['power']:
    if kind != 'flag':
        byname['P:' + name].append(k(x, y))
for n, plist in byname.items():
    if n.startswith('L:') and len(plist) < 2:
        errors.append(f'etiqueta sola: {n[2:]}')
    for p in plist[1:]:
        union(plist[0], p)
# power symbols and labels of the same name are the same net in this design
for n in ('+12V', '+5V', 'GND'):
    if byname.get('L:' + n):
        union(byname['L:' + n][0], byname['P:' + n][0])

# coincident pins of different nets
loc = collections.defaultdict(list)
for ref, pin, x, y, net in G['pins']:
    loc[k(x, y)].append((ref, pin))
for p, l in loc.items():
    if len(l) > 1:
        errors.append(f'pines superpuestos en {p}: {l}')

# rebuild nets
got = collections.defaultdict(set)
for ref, pin, x, y, net in G['pins']:
    if net is None:
        continue
    got[find(k(x, y))].add(f'{ref}.{pin}')
want = {n: set(m) for n, (m, _) in NETS.items()}
got_sets = list(got.values())
for n, s in want.items():
    if s not in got_sets:
        hit = [g for g in got_sets if g & s]
        errors.append(f'red {n} no coincide: esperado {sorted(s)} / obtenido {[sorted(h) for h in hit]}')
if len(got_sets) != len(want):
    errors.append(f'número de redes {len(got_sets)} ≠ {len(want)}')

# no-connects
nc_pts = {k(x, y) for x, y in G['nc']}
for ref, pin, x, y, net in G['pins']:
    if net is None and k(x, y) not in nc_pts:
        errors.append(f'{ref}.{pin} sin conectar y sin marca de no conexión')

# driver check for power_in pins
etype = {}
for ref, sym in SYM_OF.items():
    for num, v in pin_layout(sym).items():
        etype[(ref, v[4] if 'box' in SYMS[sym] else num)] = v[5]
flags = {find(k(x, y)) for name, x, y, kind in G['power'] if kind == 'flag'}
for root, members in got.items():
    types = [etype[tuple(m.split('.', 1))] for m in members]
    if 'power_in' in types and 'power_out' not in types and root not in flags:
        errors.append(f'red con entradas de alimentación sin fuente ni PWR_FLAG: {sorted(members)}')
    if types.count('output') + types.count('power_out') > 1:
        outs = [m for m in members if etype[tuple(m.split('.', 1))] in ('output', 'power_out')]
        if not all(o.split('.')[0] in ('U4', 'U5') for o in outs):
            errors.append(f'varias salidas en la misma red: {outs}')

print('ERRORES:', len(errors))
for e in errors: print('  -', e)
print('redes comprobadas:', len(want), '· pines:', len(G['pins']), '· etiquetas:', len(G['labels']), '· símbolos de alimentación:', len(G['power']))
