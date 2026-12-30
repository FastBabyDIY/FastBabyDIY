"""Genera los Fritzing acumulativos N01–N06 (vista Breadboard sin protoboard) desde el netlist maestro,
y un SVG/PNG de cada vista con la misma geometría."""
import os, re, zipfile, base64, itertools, collections, xml.sax.saxutils as su
from netlist import COMP, NETS, COLORS
from fzgeom import connector_centres, fzp_info

CORE = '/home/claude/fz/core'
MINE = '/home/claude/fb/fritzing/parts/svg'
OUT = '/home/claude/fb/fritzing'
os.makedirs(OUT, exist_ok=True)

# ref -> (fzp, breadboard svg, {netlist pin: connector id}, properties, is_custom)
def core(f, s): return (f'{CORE}/{f}', f'{CORE}/svg/{s}')
def mine(n): return (f'{MINE}/part.{n}.fzp', f'{MINE}/svg.breadboard.{n}_breadboard.svg')
MEGA = {'5V': 'connector258', 'GND': 'connector259', 'A8': 'connector0', 'A0': 'connector8', 'A1': 'connector9',
        'A2': 'connector10', 'A3': 'connector11', 'D5': 'connector267', 'D6': 'connector268', 'D7': 'connector269',
        'D8': 'connector243', 'D9': 'connector242', 'D10': 'connector241', 'D18/TX1': 'connector49', 'D19/RX1': 'connector48',
        'D22': 'connector345', 'D23': 'connector346', 'D24': 'connector347', 'D26': 'connector349'}
SR04 = {'VCC': 'connector0', 'TRIG': 'connector1', 'ECHO': 'connector2', 'GND': 'connector3'}
TWO = {'1': 'connector0', '2': 'connector1'}
PARTS = {
    'U1': (*core('Arduino_MEGA_2560-Rev3(fix).fzp', 'Arduino_MEGA_2560-Rev3_breadboard.svg'), MEGA, {}, False),
    'J1': (*core('hc-sr04_bf8299a_002.fzp', 'hc-sr04_bf8299a_002.svg'), SR04, {}, False),
    'J2': (*core('hc-sr04_bf8299a_002.fzp', 'hc-sr04_bf8299a_002.svg'), SR04, {}, False),
    'J3': (*core('hc-sr04_bf8299a_002.fzp', 'hc-sr04_bf8299a_002.svg'), SR04, {}, False),
    'U3': (*core('HC-05-male_fix.fzp', 'HC-05-male_breadboard.svg'),
           {'TXD': 'connector13', 'RXD': 'connector14', 'VCC': 'connector15', 'GND': 'connector17'}, {}, False),
    'D1': (*core('LED-generic-3mm.fzp', 'LED-3mm-red-leg.svg'), {'A': 'connector1', 'K': 'connector0'},
           {'color': 'Red (633nm)'}, False),
    'U2': (*mine('FB_XL4005'), {'IN+': 'connector0', 'IN-': 'connector1', 'OUT+': 'connector2', 'OUT-': 'connector3'}, {}, True),
    'U4': (*mine('FB_DRV8871'), {'IN1': 'connector0', 'IN2': 'connector1', 'OUT1': 'connector2', 'OUT2': 'connector3', 'VM': 'connector4', 'GND': 'connector5'}, {}, True),
    'U5': (*mine('FB_DRV8871'), {'IN1': 'connector0', 'IN2': 'connector1', 'OUT1': 'connector2', 'OUT2': 'connector3', 'VM': 'connector4', 'GND': 'connector5'}, {}, True),
    'B1': (*mine('FB_Bateria_UP5-12'), {'+': 'connector0', '-': 'connector1'}, {}, True),
    'M1': (*mine('FB_Motor_QL1_RS390'), TWO, {}, True),
    'M2': (*mine('FB_Motor_QL1_RS390'), TWO, {}, True),
    'F1': (*mine('FB_Portafusible'), TWO, {}, True),
    'SW1': (*mine('FB_Interruptor_general'), TWO, {}, True),
    'S1': (*mine('FB_Pulsador_panel'), TWO, {}, True),
    'S2': (*mine('FB_Pulsador_panel'), TWO, {}, True),
    'S3': (*mine('FB_Pulsador_panel'), TWO, {}, True),
    'C1': (*mine('FB_Condensador_1uF'), TWO, {}, True),
}
for r, v in {'R1': '51k', 'R2': '20k', 'R3': '330', 'R4': '1k', 'R5': '2k'}.items():
    PARTS[r] = (*core('resistor.fzp', 'resistor_220.svg'), TWO,
                {'resistance': v, 'tolerance': '±5%', 'power': '0.25W', 'pin spacing': '400 mil'}, False)

TITLES = {r: f'{r} · {COMP[r][1]}' for r in COMP}

# placement (scene px, top-left). Mega pins: top row y=9, bottom row y=180, right header x≈356–365
POS = {
    'U1': (500, 380),
    'U5': (760, 40), 'M2': (990, 70), 'U4': (760, 210), 'M1': (990, 240),
    'B1': (-120, 40), 'F1': (180, 60), 'SW1': (420, 40), 'U2': (150, 330),
    'J1': (1330, 60), 'J2': (1330, 230), 'J3': (1330, 400),
    'S1': (1000, 410), 'S2': (1110, 410), 'S3': (1220, 410),
    'U3': (1000, 560), 'R4': (900, 640), 'R5': (900, 700),
    'R1': (640, 660), 'R2': (640, 720), 'C1': (740, 690), 'R3': (920, 470), 'D1': (930, 520),
}
LEVELS = {1: ['U1', 'J1'], 2: ['S1', 'S2', 'S3'], 3: ['U3', 'R4', 'R5'],
          4: ['B1', 'F1', 'SW1', 'U2', 'U4', 'U5', 'M1', 'M2'], 5: ['J2', 'J3'], 6: ['R1', 'R2', 'C1', 'R3', 'D1']}
LEVEL_NAMES = {1: 'Sensor frontal', 2: 'Pulsadores', 3: 'Bluetooth', 4: 'Motores y alimentación',
               5: 'Sensores laterales', 6: 'Alimentación y revisión final'}
WIRE_COL = {'12V': '#b71c1c', '5V': '#e53935', 'GND': '#404040', 'AN': '#e6c229', 'DIG': '#2e9e4f',
            'COM': '#418dd9', 'PWM': '#8e44ad', 'MOT': '#ff7033'}

# geometry cache
INFO = {}
for ref, (fzp, svg, pmap, props, custom) in PARTS.items():
    mid, img, layer, conns = fzp_info(fzp)
    sids = [conns[c][1] for c in pmap.values()]
    cen, size = connector_centres(svg, sids)
    pins = {}
    for pn, cid in pmap.items():
        pins[pn] = (cid, cen[conns[cid][1]])
    INFO[ref] = dict(mid=mid, layer=layer, pins=pins, size=size, fzp=fzp, svg=svg, props=props, custom=custom)


def abspin(ref, pn):
    x, y = POS[ref]
    cid, (cx, cy) = INFO[ref]['pins'][pn]
    return cid, (x + cx, y + cy)


def exit_dir(ref, pn):
    """direction away from the part body for a pin"""
    w, h = INFO[ref]['size']
    _, (cx, cy) = INFO[ref]['pins'][pn]
    d = {'L': cx, 'R': w - cx, 'T': cy, 'B': h - cy}
    s = min(d, key=d.get)
    if ref == 'U1' and pn in ('D22', 'D23', 'D24', 'D26'):
        s = 'R'
    return {'L': (-1, 0), 'R': (1, 0), 'T': (0, -1), 'B': (0, 1)}[s]


def route(a, da, b, db, stub=18):
    a1 = (a[0] + da[0] * stub, a[1] + da[1] * stub)
    b1 = (b[0] + db[0] * stub, b[1] + db[1] * stub)
    if da[0] != 0:            # horizontal exit: go across at mid-x? use L via b1 corner
        mid = (b1[0], a1[1]) if db[1] != 0 else ((a1[0] + b1[0]) / 2, a1[1])
        pts = [a, a1, mid] + ([(mid[0], b1[1])] if db[1] == 0 else []) + [b1, b]
    else:
        mid = (a1[0], b1[1]) if db[0] != 0 else (a1[0], (a1[1] + b1[1]) / 2)
        pts = [a, a1, mid] + ([(b1[0], mid[1])] if db[0] == 0 else []) + [b1, b]
    out = [pts[0]]
    for p in pts[1:]:
        if abs(p[0] - out[-1][0]) > 0.01 or abs(p[1] - out[-1][1]) > 0.01:
            out.append(p)
    return out


def build(level):
    from router import Router, tree_segments
    refs = [r for l in range(1, level + 1) for r in LEVELS[l]]
    present = set(refs)
    mi = itertools.count(1000)
    idx = {r: next(mi) for r in refs}
    R = Router([(POS[r][0], POS[r][1], *INFO[r]['size']) for r in refs])
    nets = []
    for net, (mem, typ) in NETS.items():
        pins = [m.split('.', 1) for m in mem if m.split('.', 1)[0] in present]
        if len(pins) >= 2:
            nets.append((net, typ, pins))
    # stubs first (reserve exits)
    stubs = {}
    for net, typ, pins in nets:
        for r, p in pins:
            cid, pt = abspin(r, p)
            node, pts = R.stub(pt, exit_dir(r, p), r)
            R.node_use[node][net] = 'x'
            stubs[(r, p)] = (node, pts, cid, pt)
            for o in refs:
                if o == r: continue
                ox, oy = POS[o]; ow, oh = INFO[o]['size']
                for q0, q1 in zip(pts[:-1], pts[1:]):
                    if (min(q0[0], q1[0]) < ox + ow and max(q0[0], q1[0]) > ox and
                            min(q0[1], q1[1]) < oy + oh and max(q0[1], q1[1]) > oy):
                        print(f'  AVISO: salida de {r}.{p} cruza {o}')
    def span(item):
        net, typ, pins = item
        xs = [stubs[(r, p)][0][0] for r, p in pins]; ys = [stubs[(r, p)][0][1] for r, p in pins]
        return (len(pins) > 2, max(xs) - min(xs) + max(ys) - min(ys))
    drawn, failed = [], []
    segs_by_net = {}
    for net, typ, pins in sorted(nets, key=span):
        nodes = [stubs[(r, p)][0] for r, p in pins]
        tree = {nodes[0]}
        edges = set()
        rest = nodes[1:]
        while rest:
            tgt = min(rest, key=lambda n: min(abs(n[0] - t[0]) + abs(n[1] - t[1]) for t in tree))
            rest.remove(tgt)
            path = R.search(net, tree, tgt)
            if path is None:
                failed.append(net); continue
            R.commit(net, path)
            edges |= {frozenset((a_, b_)) for a_, b_ in zip(path[:-1], path[1:])}
            tree |= set(path)
        segs = tree_segments(R, edges, [stubs[(r, p)][1] for r, p in pins])
        segs_by_net[net] = (typ, segs, pins)
        for s0, s1 in segs:
            drawn.append(([s0, s1], WIRE_COL[typ], net))
    # Fritzing wires from segments
    key = lambda p: (round(p[0], 2), round(p[1], 2))
    pinpt = {}
    for (r, p), (node, pts, cid, pt) in stubs.items():
        pinpt[key(pt)] = (r, cid)
    wires = []
    ends = collections.defaultdict(list)
    for net, (typ, segs, pins) in segs_by_net.items():
        for s0, s1 in segs:
            wid = next(mi)
            wires.append([wid, s0, s1, WIRE_COL[typ], None, None])
            ends[(net, key(s0))].append((wid, 'connector0'))
            ends[(net, key(s1))].append((wid, 'connector1'))
    conn_links = collections.defaultdict(list)
    wire_links = collections.defaultdict(list)   # (wid, end) -> [(other wid, other end)] or part
    for (net, k), lst in ends.items():
        part = pinpt.get(k)
        for wid, end in lst:
            if part:
                wire_links[(wid, end)].append(('part', part[0], part[1]))
                conn_links[part].append((wid, end))
            for wid2, end2 in lst:
                if (wid2, end2) != (wid, end):
                    wire_links[(wid, end)].append(('wire', wid2, end2))
    if failed:
        print('  sin ruta:', failed)
    # ---------------- .fz XML
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<module fritzingVersion="1.0.8" icon=".png">',
         '    <views>',
         '        <view name="breadboardView" backgroundColor="#ffffff" gridSize="0.1in" showGrid="1" alignToGrid="0" viewFromBelow="0" colorWiresByLength="0"/>',
         '        <view name="schematicView" backgroundColor="#ffffff" gridSize="0.1in" showGrid="1" alignToGrid="1" viewFromBelow="0"/>',
         '        <view name="pcbView" backgroundColor="#333333" gridSize="0.05in" showGrid="1" alignToGrid="1" viewFromBelow="0"/>',
         '    </views>', '    <instances>']
    z = 2.5
    for r in refs:
        inf = INFO[r]; x, y = POS[r]
        path = os.path.basename(inf['fzp'])
        props = ''.join(f'            <property name="{k}" value="{su.escape(v)}"/>\n' for k, v in inf['props'].items())
        cx = ''
        for pn, (cid, _) in inf['pins'].items():
            links = conn_links.get((r, cid), [])
            if not links:
                continue
            cx += (f'                    <connector connectorId="{cid}" layer="{inf["layer"]}"><geometry x="0" y="0"/><connects>'
                   + ''.join(f'<connect connectorId="{end}" modelIndex="{wid}" layer="breadboardWire"/>' for wid, end in links)
                   + '</connects></connector>\n')
        z += 0.0001
        L.append(f'        <instance moduleIdRef="{inf["mid"]}" modelIndex="{idx[r]}" path="{path}">\n{props}'
                 f'            <title>{su.escape(TITLES[r])}</title>\n'
                 f'            <views>\n                <breadboardView layer="{inf["layer"]}">\n'
                 f'                    <geometry z="{z:.5f}" x="{x}" y="{y}"/>\n'
                 f'                    <connectors>\n{cx}                    </connectors>\n'
                 f'                </breadboardView>\n            </views>\n        </instance>')
    for n, (wid, p0, p1, color, _, _) in enumerate(wires, 1):
        def conns(end):
            out = ''
            for e in wire_links.get((wid, end), []):
                if e[0] == 'part':
                    out += f'<connect connectorId="{e[2]}" modelIndex="{idx[e[1]]}" layer="{INFO[e[1]]["layer"]}"/>'
                else:
                    out += f'<connect connectorId="{e[2]}" modelIndex="{e[1]}" layer="breadboardWire"/>'
            return out
        L.append(f'        <instance moduleIdRef="WireModuleID" modelIndex="{wid}" path="wire.fzp">\n'
                 f'            <title>Wire{n}</title>\n            <views>\n                <breadboardView layer="breadboardWire">\n'
                 f'                    <geometry z="3.5" x="{p0[0]:.3f}" y="{p0[1]:.3f}" x1="0" y1="0" x2="{p1[0]-p0[0]:.3f}" y2="{p1[1]-p0[1]:.3f}" wireFlags="64"/>\n'
                 f'                    <wireExtras mils="22.2222" color="{color}" opacity="1" banded="0"/>\n'
                 f'                    <connectors>\n'
                 f'                        <connector connectorId="connector0" layer="breadboardWire"><geometry x="0" y="0"/><connects>{conns("connector0")}</connects></connector>\n'
                 f'                        <connector connectorId="connector1" layer="breadboardWire"><geometry x="0" y="0"/><connects>{conns("connector1")}</connects></connector>\n'
                 f'                    </connectors>\n                </breadboardView>\n            </views>\n        </instance>')
    L += ['    </instances>', '</module>']
    name = f'FB_N0{level}_{LEVEL_NAMES[level].replace(" ", "_")}'
    fz = '\n'.join(L)
    # ---------------- .fzz (fz + custom parts)
    with zipfile.ZipFile(f'{OUT}/{name}.fzz', 'w', zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(f'{name}.fz', fz)
        added = set()
        for r in refs:
            if INFO[r]['custom'] and INFO[r]['fzp'] not in added:
                added.add(INFO[r]['fzp'])
                base = os.path.basename(INFO[r]['fzp'])[5:-4]
                for kind in ('breadboard', 'schematic', 'icon'):
                    zf.write(f'{MINE}/svg.{kind}.{base}_{kind}.svg', f'svg.{kind}.{base}_{kind}.svg')
                zf.write(INFO[r]['fzp'], os.path.basename(INFO[r]['fzp']))
    render(name, level, refs, drawn)
    return name, len(wires), len(refs)


def nested(svgpath, x, y, w, h):
    s = open(svgpath, encoding='utf-8', errors='ignore').read()
    s = re.sub(r'<\?xml[^>]*\?>', '', s)
    s = re.sub(r'<!DOCTYPE[^>]*>', '', s)
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    m = re.search(r'<svg\b[^>]*>', s, re.S)
    tag = m.group(0)
    vb = re.search(r'viewBox="([^"]*)"', tag)
    attrs = ' '.join(re.findall(r'xmlns(?::\w+)?="[^"]*"', tag))
    vbs = f'viewBox="{vb.group(1)}"' if vb else ''
    new = f'<svg {attrs} x="{x}" y="{y}" width="{w}" height="{h}" {vbs} preserveAspectRatio="none">'
    return s[:m.start()] + new + s[m.end():]


def render(name, level, refs, drawn):
    xs, ys = [], []
    for r in refs:
        x, y = POS[r]; w, h = INFO[r]['size']; xs += [x, x + w]; ys += [y, y + h]
    for path, c, n in drawn:
        xs += [p[0] for p in path]; ys += [p[1] for p in path]
    x0, y0, x1, y1 = min(xs) - 40, min(ys) - 70, max(xs) + 40, max(ys) + 40
    body = [f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="#ffffff"/>',
            f'<text x="{x0+20}" y="{y0+32}" font-family="DejaVu Sans, Arial" font-size="22" font-weight="bold" fill="#176A79">'
            f'FastBabyDIY · Nivel 0{level} · {LEVEL_NAMES[level]}</text>',
            f'<text x="{x0+20}" y="{y0+54}" font-family="DejaVu Sans, Arial" font-size="12" fill="#55606B">'
            f'Vista Breadboard sin protoboard · generada con la misma geometría que {name}.fzz · conceptual</text>']
    for r in refs:
        x, y = POS[r]; w, h = INFO[r]['size']
        body.append(nested(INFO[r]['svg'], x, y, w, h))
        if r not in ('U1',):
            body.append(f'<text x="{x}" y="{y-4}" font-family="DejaVu Sans, Arial" font-size="11" font-weight="bold" fill="#263746">{r}</text>')
    for path, c, n in drawn:
        pts = ' '.join(f'{p[0]:.1f},{p[1]:.1f}' for p in path)
        body.append(f'<polyline points="{pts}" fill="none" stroke="#00000055" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>')
        body.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>')
    cnt = collections.Counter()
    for path, c, n in drawn:
        for p in (path[0], path[-1]):
            cnt[(round(p[0], 1), round(p[1], 1), c)] += 1
    for (x, y, c), k in cnt.items():
        if k >= 3:
            body.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{c}" stroke="#222" stroke-width="0.6"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
           f'width="{(x1-x0):.0f}" height="{(y1-y0):.0f}" viewBox="{x0} {y0} {x1-x0} {y1-y0}">' + '\n'.join(body) + '</svg>')
    open(f'{OUT}/{name}_breadboard.svg', 'w').write(svg)
    import cairosvg
    cairosvg.svg2png(bytestring=svg.encode(), write_to=f'{OUT}/{name}_breadboard.png', scale=1.6)


if __name__ == '__main__':
    for lv in range(1, 7):
        print(build(lv))
