"""Reconstruye la conectividad de cada .fzz generado (solo desde el XML) y la compara con el netlist."""
import zipfile, glob, collections, xml.etree.ElementTree as ET
from netlist import NETS
from fritzing_gen import LEVELS, PARTS, INFO

total_err = 0
for lv in range(1, 7):
    fzz = glob.glob(f'/home/claude/fb/fritzing/FB_N0{lv}_*.fzz')[0]
    z = zipfile.ZipFile(fzz)
    fzname = [n for n in z.namelist() if n.endswith('.fz')][0]
    root = ET.fromstring(z.read(fzname))
    ins = {i.get('modelIndex'): i for i in root.find('instances')}
    P = {}
    def f(a):
        P.setdefault(a, a)
        while P[a] != a:
            P[a] = P[P[a]]; a = P[a]
        return a
    def u(a, b): P[f(a)] = f(b)
    title2ref = {}
    errs = []
    for mi, i in ins.items():
        bv = i.find('views/breadboardView')
        if i.get('moduleIdRef') == 'WireModuleID':
            u((mi, 'connector0'), (mi, 'connector1'))
        else:
            title2ref[mi] = i.findtext('title').split(' ')[0]
        for c in bv.iter('connector'):
            for cc in c.iter('connect'):
                other = cc.get('modelIndex')
                if other not in ins:
                    errs.append(f'connect a modelIndex inexistente {other}')
                u((mi, c.get('connectorId')), (other, cc.get('connectorId')))
        # symmetry: every connect must be mirrored
    for mi, i in ins.items():
        for c in i.find('views/breadboardView').iter('connector'):
            for cc in c.iter('connect'):
                o = ins[cc.get('modelIndex')]
                back = [x for x in o.find('views/breadboardView').iter('connector') if x.get('connectorId') == cc.get('connectorId')]
                if not back or not any(y.get('modelIndex') == mi and y.get('connectorId') == c.get('connectorId') for y in back[0].iter('connect')):
                    errs.append(f'conexión no recíproca {mi}.{c.get("connectorId")} -> {cc.get("modelIndex")}')
    present = {r for l in range(1, lv + 1) for r in LEVELS[l]}
    ref2mi = {v: k for k, v in title2ref.items()}
    got = collections.defaultdict(set)
    for r in present:
        for pn, (cid, _) in INFO[r]['pins'].items():
            got[f((ref2mi[r], cid))].add(f'{r}.{pn}')
    want = []
    for n, (mem, _) in NETS.items():
        s = {m for m in mem if m.split('.')[0] in present}
        if len(s) >= 2:
            want.append(s)
    gs = [g for g in got.values() if len(g) >= 2]
    for s in want:
        if s not in gs:
            errs.append(f'red no reproducida: {sorted(s)}')
    if len(gs) != len(want):
        errs.append(f'{len(gs)} redes en el .fzz frente a {len(want)} esperadas')
    print(f'N0{lv}: piezas {len(present)} · cables {sum(1 for i in ins.values() if i.get("moduleIdRef")=="WireModuleID")} · redes {len(want)} · errores {len(errs)}')
    for e in errs[:5]: print('   ', e)
    total_err += len(errs)
print('TOTAL ERRORES', total_err)
