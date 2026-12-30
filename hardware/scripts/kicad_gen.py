"""Genera el proyecto KiCad (v7/v8) del Nivel 06 a partir de netlist.py.
Estilo: símbolos propios con pines reales, cada pin con un tramo de cable y etiqueta
de red; alimentaciones con símbolos de power y PWR_FLAG para el ERC.
"""
import uuid, os, json
from netlist import COMP, NETS, NC, pins_of

G = 2.54
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'kicad')
PROJ = 'FB_N06'
os.makedirs(OUT, exist_ok=True)
U = lambda: str(uuid.uuid4())
ROOT = U()
FONT = '(effects (font (size 1.27 1.27)))'
HIDE = '(effects (font (size 1.27 1.27)) hide)'

# ---------------------------------------------------------------------------
# Symbol definitions: kind 'box' -> pins on sides; 'two' -> 2-pin vertical
# pin: (name, number, etype, side)
# ---------------------------------------------------------------------------
SYMS = {
    'Arduino_Mega2560': dict(ref='U', box=(12.7, 27.94), pins=[
        ('VIN', 'VIN', 'power_in', 'T'), ('D26', 'D26', 'bidirectional', 'L'), ('A8', 'A8', 'input', 'L'),
        ('5V', '5V', 'power_in', 'T'), ('3V3', '3V3', 'power_out', 'T'),
        ('GND', 'GND', 'power_in', 'B'),
        ('D19/RX1', 'D19', 'input', 'L'), ('D18/TX1', 'D18', 'output', 'L'),
        ('D22', 'D22', 'bidirectional', 'L'), ('D23', 'D23', 'bidirectional', 'L'), ('D24', 'D24', 'bidirectional', 'L'),
        ('D6', 'D6', 'output', 'R'), ('D5', 'D5', 'output', 'R'), ('D10', 'D10', 'output', 'R'), ('D9', 'D9', 'output', 'R'),
        ('D7', 'D7', 'output', 'R'), ('D8', 'D8', 'input', 'R'), ('A0', 'A0', 'output', 'R'), ('A1', 'A1', 'input', 'R'),
        ('A2', 'A2', 'output', 'R'), ('A3', 'A3', 'input', 'R')]),
    'XL4005': dict(ref='U', box=(10.16, 5.08), pins=[
        ('IN+', 'IN+', 'power_in', 'L'), ('IN-', 'IN-', 'passive', 'L'),
        ('OUT+', 'OUT+', 'power_out', 'R'), ('OUT-', 'OUT-', 'passive', 'R')]),
    'DRV8871_Module': dict(ref='U', box=(10.16, 7.62), pins=[
        ('VM', 'VM', 'power_in', 'T'), ('GND', 'GND', 'power_in', 'B'),
        ('IN1', 'IN1', 'input', 'L'), ('IN2', 'IN2', 'input', 'L'),
        ('OUT1', 'OUT1', 'output', 'R'), ('OUT2', 'OUT2', 'output', 'R')]),
    'HC-05': dict(ref='U', box=(10.16, 10.16), pins=[
        ('VCC', 'VCC', 'power_in', 'L'), ('GND', 'GND', 'power_in', 'L'),
        ('STATE', 'STATE', 'output', 'L'), ('EN', 'EN', 'input', 'L'),
        ('TXD', 'TXD', 'output', 'R'), ('RXD', 'RXD', 'input', 'R')]),
    'HC-SR04': dict(ref='J', box=(7.62, 6.35), pins=[
        ('VCC', 'VCC', 'power_in', 'L'), ('TRIG', 'TRIG', 'input', 'L'),
        ('ECHO', 'ECHO', 'output', 'L'), ('GND', 'GND', 'power_in', 'L')]),
    'R': dict(ref='R', two='R'), 'C': dict(ref='C', two='C'), 'LED': dict(ref='D', two='LED'),
    'SW_Push': dict(ref='S', two='SW'), 'SW_SPST': dict(ref='SW', two='SW'),
    'Fuse': dict(ref='F', two='F'), 'Motor_DC': dict(ref='M', two='M'), 'Battery': dict(ref='BT', two='BAT'),
}
SYM_OF = {'U1': 'Arduino_Mega2560', 'U2': 'XL4005', 'U3': 'HC-05', 'U4': 'DRV8871_Module', 'U5': 'DRV8871_Module',
          'J1': 'HC-SR04', 'J2': 'HC-SR04', 'J3': 'HC-SR04', 'R1': 'R', 'R2': 'R', 'R3': 'R', 'R4': 'R', 'R5': 'R',
          'C1': 'C', 'D1': 'LED', 'S1': 'SW_Push', 'S2': 'SW_Push', 'S3': 'SW_Push', 'SW1': 'SW_SPST', 'F1': 'Fuse',
          'M1': 'Motor_DC', 'M2': 'Motor_DC', 'B1': 'Battery'}
# 2-pin parts: pin numbers (top, bottom) as used in the netlist
TWO_PINS = {'R': ('1', '2'), 'C': ('1', '2'), 'LED': ('A', 'K'), 'SW_Push': ('1', '2'), 'SW_SPST': ('1', '2'),
            'Fuse': ('1', '2'), 'Motor_DC': ('1', '2'), 'Battery': ('+', '-')}
SCHEMATIC_VALUE = {'B1': '12 V / 5 Ah GEL', 'F1': '7,5 A lento*', 'SW1': '12 V / 10 A*'}
# No PCB is part of this design: commercial modules mount on the removable tray.
FP = {'R': 'Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal',
      'C': 'Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm', 'LED': 'LED_THT:LED_D3.0mm'}


def pin_layout(sym):
    """Return {number: (px, py, angle, length, name, etype)} in symbol coords (y up)."""
    s = SYMS[sym]
    out = {}
    if 'two' in s:
        top, bot = TWO_PINS[sym]
        out[top] = (0, 3.81, 270, 1.27, top, 'passive')
        out[bot] = (0, -3.81, 90, 1.27, bot, 'passive')
        return out
    hw, hh = s['box']
    L = 5.08
    sides = {k: [p for p in s['pins'] if p[3] == k] for k in 'LRTB'}
    for k, plist in sides.items():
        n = len(plist)
        for i, (name, num, et, _) in enumerate(plist):
            off = (i - (n - 1) / 2) * G
            if k == 'L':
                out[num] = (-hw - L, round(-off / G) * G if n % 2 else (-off), 0, L, name, et)
            elif k == 'R':
                out[num] = (hw + L, round(-off / G) * G if n % 2 else (-off), 180, L, name, et)
            elif k == 'T':
                out[num] = (off, hh + L, 270, L, name, et)
            else:
                out[num] = (off, -hh - L, 90, L, name, et)
    # snap to 1.27 grid
    return {k: (round(v[0] / 1.27) * 1.27, round(v[1] / 1.27) * 1.27) + v[2:] for k, v in out.items()}


def f(v):
    return ('%.4f' % v).rstrip('0').rstrip('.')


def lib_symbol(sym):
    s = SYMS[sym]
    name = 'FastBabyDIY:' + sym
    lines = [f'(symbol "{name}" (pin_names (offset 1.016)) (in_bom yes) (on_board yes)',
             f'  (property "Reference" "{s["ref"]}" (at 0 0 0) {FONT})',
             f'  (property "Value" "{sym}" (at 0 -2.54 0) {FONT})',
             f'  (property "Footprint" "{FP.get(sym, "")}" (at 0 0 0) {HIDE})',
             f'  (property "Datasheet" "" (at 0 0 0) {HIDE})']
    g = []
    if 'two' in s:
        t = s['two']
        if t == 'R':
            g.append('(rectangle (start -1.016 2.54) (end 1.016 -2.54) (stroke (width 0.254) (type default)) (fill (type none)))')
        elif t == 'C':
            g += ['(polyline (pts (xy -2.032 0.762) (xy 2.032 0.762)) (stroke (width 0.508) (type default)) (fill (type none)))',
                  '(polyline (pts (xy -2.032 -0.762) (xy 2.032 -0.762)) (stroke (width 0.508) (type default)) (fill (type none)))',
                  '(polyline (pts (xy 0 2.54) (xy 0 0.762)) (stroke (width 0) (type default)) (fill (type none)))',
                  '(polyline (pts (xy 0 -2.54) (xy 0 -0.762)) (stroke (width 0) (type default)) (fill (type none)))']
        elif t == 'LED':
            g += ['(polyline (pts (xy -1.27 1.27) (xy 1.27 1.27) (xy 0 -1.27) (xy -1.27 1.27)) (stroke (width 0.254) (type default)) (fill (type none)))',
                  '(polyline (pts (xy -1.27 -1.27) (xy 1.27 -1.27)) (stroke (width 0.254) (type default)) (fill (type none)))',
                  '(polyline (pts (xy 0 2.54) (xy 0 1.27)) (stroke (width 0) (type default)) (fill (type none)))',
                  '(polyline (pts (xy 0 -2.54) (xy 0 -1.27)) (stroke (width 0) (type default)) (fill (type none)))',
                  '(polyline (pts (xy 1.778 0.254) (xy 3.048 -1.016)) (stroke (width 0) (type default)) (fill (type none)))',
                  '(polyline (pts (xy 1.778 1.27) (xy 3.048 0)) (stroke (width 0) (type default)) (fill (type none)))']
        elif t == 'SW':
            g += ['(circle (center 0 2.032) (radius 0.508) (stroke (width 0) (type default)) (fill (type none)))',
                  '(circle (center 0 -2.032) (radius 0.508) (stroke (width 0) (type default)) (fill (type none)))',
                  '(polyline (pts (xy -0.508 -1.524) (xy -1.524 1.778)) (stroke (width 0.254) (type default)) (fill (type none)))',
                  '(polyline (pts (xy 0 2.54) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none)))']
        elif t == 'F':
            g += ['(rectangle (start -0.762 2.54) (end 0.762 -2.54) (stroke (width 0.254) (type default)) (fill (type none)))',
                  '(polyline (pts (xy 0 2.54) (xy 0 -2.54)) (stroke (width 0) (type default)) (fill (type none)))']
        elif t == 'M':
            g += ['(circle (center 0 0) (radius 2.286) (stroke (width 0.254) (type default)) (fill (type background)))',
                  '(text "M" (at 0 0 0) (effects (font (size 1.524 1.524))))',
                  '(polyline (pts (xy 0 2.54) (xy 0 2.286)) (stroke (width 0) (type default)) (fill (type none)))',
                  '(polyline (pts (xy 0 -2.54) (xy 0 -2.286)) (stroke (width 0) (type default)) (fill (type none)))']
        elif t == 'BAT':
            g += ['(polyline (pts (xy -2.286 1.016) (xy 2.286 1.016)) (stroke (width 0.254) (type default)) (fill (type none)))',
                  '(polyline (pts (xy -1.27 0) (xy 1.27 0)) (stroke (width 0.508) (type default)) (fill (type none)))',
                  '(polyline (pts (xy -2.286 -1.016) (xy 2.286 -1.016)) (stroke (width 0.254) (type default)) (fill (type none)))',
                  '(polyline (pts (xy 0 2.54) (xy 0 1.016)) (stroke (width 0) (type default)) (fill (type none)))',
                  '(polyline (pts (xy 0 -2.54) (xy 0 -1.016)) (stroke (width 0) (type default)) (fill (type none)))',
                  '(text "+" (at 1.27 2.032 0) (effects (font (size 1.27 1.27))))']
    else:
        hw, hh = s['box']
        g.append(f'(rectangle (start {f(-hw)} {f(hh)}) (end {f(hw)} {f(-hh)}) (stroke (width 0.254) (type default)) (fill (type background)))')
    lines.append(f'  (symbol "{sym}_0_1" ' + ' '.join(g) + ')')
    pins = []
    for num, (px, py, ang, ln, nm, et) in pin_layout(sym).items():
        nmtxt = nm if 'box' in s else '~'
        pins.append(f'(pin {et} line (at {f(px)} {f(py)} {ang}) (length {f(ln)}) '
                    f'(name "{nmtxt}" {FONT}) (number "{num}" {FONT}))')
    if 'two' in s:
        lines.append(f'  (symbol "{sym}_1_1" ' + ' '.join(pins) + ')')
    else:
        lines.append(f'  (symbol "{sym}_1_1" ' + ' '.join(pins) + ')')
    lines.append(')')
    return '\n'.join('  ' + l for l in lines)


def power_lib(name, kind):
    """kind: up (+12V/+5V), gnd, flag"""
    lid = f'FastBabyDIY:{name}'
    if kind == 'up':
        gfx = ('(polyline (pts (xy -0.762 1.27) (xy 0 2.54) (xy 0.762 1.27)) (stroke (width 0) (type default)) (fill (type none))) '
               '(polyline (pts (xy 0 0) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none)))')
        pin = f'(pin power_in line (at 0 0 90) (length 0) hide (name "{name}" {FONT}) (number "1" {FONT}))'
        vat = '(at 0 3.556 0)'
    elif kind == 'gnd':
        gfx = ('(polyline (pts (xy 0 0) (xy 0 -1.27) (xy 1.27 -1.27) (xy 0 -2.54) (xy -1.27 -1.27) (xy 0 -1.27)) '
               '(stroke (width 0) (type default)) (fill (type none)))')
        pin = f'(pin power_in line (at 0 0 270) (length 0) hide (name "GND" {FONT}) (number "1" {FONT}))'
        vat = '(at 0 -3.81 0)'
    else:
        gfx = ('(polyline (pts (xy 0 0) (xy 0 1.27) (xy -1.016 1.905) (xy 0 2.54) (xy 1.016 1.905) (xy 0 1.27)) '
               '(stroke (width 0) (type default)) (fill (type none)))')
        pin = f'(pin power_out line (at 0 0 90) (length 0) hide (name "pwr" {FONT}) (number "1" {FONT}))'
        vat = '(at 0 3.81 0)'
    ref = '#FLG' if kind == 'flag' else '#PWR'
    return (f'  (symbol "{lid}" (power) (pin_names (offset 0)) (in_bom yes) (on_board yes)\n'
            f'    (property "Reference" "{ref}" (at 0 -6.35 0) {HIDE})\n'
            f'    (property "Value" "{name}" {vat} {FONT})\n'
            f'    (property "Footprint" "" (at 0 0 0) {HIDE})\n'
            f'    (property "Datasheet" "" (at 0 0 0) {HIDE})\n'
            f'    (symbol "{name}_0_1" {gfx})\n'
            f'    (symbol "{name}_1_1" {pin})\n  )')


# ---------------------------------------------------------------------------
# Placement (mm, schematic coords: y grows downward). All on the 2.54 grid.
# ---------------------------------------------------------------------------
def g(v):
    return round(v / G) * G

PLACE = {  # ref: (x, y)
    'B1': (40.64, 71.12), 'F1': (66.04, 71.12), 'SW1': (111.76, 71.12), 'U2': (154.94, 71.12),
    'R1': (40.64, 124.46), 'R2': (40.64, 144.78), 'C1': (60.96, 144.78), 'R3': (86.36, 124.46), 'D1': (86.36, 144.78),
    'U3': (50.8, 200.66), 'R4': (101.6, 190.5), 'R5': (101.6, 210.82),
    'U1': (205.74, 152.4),
    'S1': (180.34, 241.3), 'S2': (205.74, 241.3), 'S3': (231.14, 241.3),
    'U4': (322.58, 71.12), 'M1': (370.84, 71.12), 'U5': (322.58, 116.84), 'M2': (370.84, 116.84),
    'J1': (330.2, 167.64), 'J2': (330.2, 195.58), 'J3': (330.2, 223.52),
}
PLACE = {k: (g(x), g(y)) for k, (x, y) in PLACE.items()}

POWER_NETS = {'+12V': 'up', '+5V': 'up', 'GND': 'gnd'}

items = []        # schematic body s-exprs
geom = {'pins': [], 'wires': [], 'labels': [], 'power': [], 'nc': [], 'syms': []}  # for checks/render
pwr_count = [0]
LABEL_SKIP = {('R1', '2'), ('R2', '1'), ('C1', '1'), ('R3', '2'), ('D1', 'A'), ('R4', '2'), ('R5', '1')}


def place_power(name, x, y, rot=0):
    pwr_count[0] += 1
    kind = POWER_NETS.get(name, 'flag') if name != 'PWR_FLAG' else 'flag'
    lib = 'PWR_FLAG' if kind == 'flag' else name
    ref = f'#FLG0{pwr_count[0]:02d}' if kind == 'flag' else f'#PWR0{pwr_count[0]:02d}'
    vy = y - 3.81 if kind in ('up', 'flag') else y + 3.81
    items.append(f'  (symbol (lib_id "FastBabyDIY:{lib}") (at {f(x)} {f(y)} {rot}) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid {U()})\n'
                 f'    (property "Reference" "{ref}" (at {f(x)} {f(y + 6)} 0) {HIDE})\n'
                 f'    (property "Value" "{lib}" (at {f(x)} {f(vy)} 0) {FONT})\n'
                 f'    (property "Footprint" "" (at {f(x)} {f(y)} 0) {HIDE})\n'
                 f'    (property "Datasheet" "" (at {f(x)} {f(y)} 0) {HIDE})\n'
                 f'    (pin "1" (uuid {U()}))\n'
                 f'    (instances (project "{PROJ}" (path "/{ROOT}" (reference "{ref}") (unit 1))))\n  )')
    geom['power'].append((lib if kind != 'flag' else 'PWR_FLAG', x, y, kind))


def wire(x1, y1, x2, y2, net=None):
    items.append(f'  (wire (pts (xy {f(x1)} {f(y1)}) (xy {f(x2)} {f(y2)})) (stroke (width 0) (type default)) (uuid {U()}))')
    geom['wires'].append((x1, y1, x2, y2, net))


def label(name, x, y, ang):
    just = 'left bottom' if ang == 0 else 'right bottom' if ang == 180 else 'left bottom'
    items.append(f'  (label "{name}" (at {f(x)} {f(y)} {ang}) (fields_autoplaced) '
                 f'(effects (font (size 1.27 1.27)) (justify {just})) (uuid {U()}))')
    geom['labels'].append((name, x, y, ang))


netcolor = {n: t for n, (_, t) in NETS.items()}
for ref, (x, y) in PLACE.items():
    sym = SYM_OF[ref]
    val, desc, lvl, prop = COMP[ref]
    val = SCHEMATIC_VALUE.get(ref, val)
    layout = pin_layout(sym)
    s = SYMS[sym]
    if 'two' in s:
        rx, ry = x + 2.54, y - 1.27
        vx, vy = x + 2.54, y + 1.27
        rj = '(justify left)'
    else:
        hw, hh = s['box']
        rx, ry = x - hw, y - hh - 1.27
        vx, vy = x - hw, y + hh + 2.54
        rj = '(justify left)'
    pinlines = '\n'.join(f'    (pin "{num}" (uuid {U()}))' for num in layout)
    items.append(f'  (symbol (lib_id "FastBabyDIY:{sym}") (at {f(x)} {f(y)} 0) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid {U()})\n'
                 f'    (property "Reference" "{ref}" (at {f(rx)} {f(ry)} 0) (effects (font (size 1.27 1.27)) {rj}))\n'
                 f'    (property "Value" "{val}" (at {f(vx)} {f(vy)} 0) (effects (font (size 1.27 1.27)) {rj}))\n'
                 f'    (property "Footprint" "{FP.get(sym, "")}" (at {f(x)} {f(y)} 0) {HIDE})\n'
                 f'    (property "Datasheet" "" (at {f(x)} {f(y)} 0) {HIDE})\n'
                 f'    (property "Descripcion" "{desc}" (at {f(x)} {f(y)} 0) {HIDE})\n'
                 f'    (property "Nivel" "N0{lvl}" (at {f(x)} {f(y)} 0) {HIDE})\n'
                 f'{pinlines}\n'
                 f'    (instances (project "{PROJ}" (path "/{ROOT}" (reference "{ref}") (unit 1))))\n  )')
    geom['syms'].append((ref, sym, x, y, val))
    pn = dict(pins_of(ref))
    for num, (px, py, ang, ln, nm, et) in layout.items():
        # netlist uses pin *names* for box parts (e.g. D18/TX1), numbers for 2-pin parts
        key = nm if 'box' in s else num
        net = pn.get(key, 'NOTFOUND')
        cx, cy = x + px, y - py
        geom['pins'].append((ref, key, cx, cy, net))
        # outward direction = opposite of pin angle
        d = {0: (-1, 0), 180: (1, 0), 270: (0, -1), 90: (0, 1)}[ang]
        if net is None:
            items.append(f'  (no_connect (at {f(cx)} {f(cy)}) (uuid {U()}))')
            geom['nc'].append((cx, cy))
            continue
        assert net != 'NOTFOUND', (ref, key)
        stub = 2 * G
        ex, ey = cx + d[0] * stub, cy + d[1] * stub
        wire(cx, cy, ex, ey, net)
        if net in POWER_NETS:
            if net == 'GND' and d[1] == -1:       # GND on a top pin: route sideways then down
                ex2 = ex + 2 * G
                wire(ex, ey, ex2, ey, net); wire(ex2, ey, ex2, ey + 2 * G, net)
                place_power(net, ex2, ey + 2 * G)
            elif net != 'GND' and d[1] == 1:       # supply on a bottom pin
                ex2 = ex + 2 * G
                wire(ex, ey, ex2, ey, net); wire(ex2, ey, ex2, ey - 2 * G, net)
                place_power(net, ex2, ey - 2 * G)
            else:
                place_power(net, ex, ey)
        else:
            if (ref, key) not in LABEL_SKIP:
                # Keep labels horizontal. For vertical two-terminal pins, place text
                # left of the stub so it does not run through the component value.
                ang_l = 180 if d[0] == -1 or d[1] != 0 else 0
                label(net, ex, ey, ang_l)


def pin_tip(ref, pin):
    """Endpoint of the 5.08 mm wire stub for a named netlist pin."""
    sym = SYM_OF[ref]
    layout = pin_layout(sym)
    s = SYMS[sym]
    num = next(n for n, v in layout.items() if (v[4] if 'box' in s else n) == pin)
    px, py, ang, _, _, _ = layout[num]
    x, y = PLACE[ref]
    cx, cy = x + px, y - py
    d = {0: (-1, 0), 180: (1, 0), 270: (0, -1), 90: (0, 1)}[ang]
    return cx + d[0] * 2 * G, cy + d[1] * 2 * G


# Local passive networks are drawn as actual wires to avoid overlapping duplicate labels.
for a, b, net in [
    (('R1', '2'), ('R2', '1'), 'VBAT_SENSE'),
    (('R2', '1'), ('C1', '1'), 'VBAT_SENSE'),
    (('R3', '2'), ('D1', 'A'), 'LED_A'),
    (('R4', '2'), ('R5', '1'), 'HC05_RXD'),
]:
    wire(*pin_tip(*a), *pin_tip(*b), net)
label('VBAT_SENSE', *pin_tip('R2', '1'), 180)
label('HC05_RXD', *pin_tip('R5', '1'), 180)

# PWR_FLAGs on the nets fed only by passive parts
for net, (x, y) in {'+12V': (124.46, 50.8), 'GND': (50.8, 93.98)}.items():
    x, y = g(x), g(y)
    place_power('PWR_FLAG', x, y)
    if net == 'GND':
        wire(x, y, x, y + G, net); place_power('GND', x, y + G)
    else:
        wire(x, y, x, y + G, net); place_power('+12V', x, y + G)

# notes on the sheet
notes = [
    (20.32, 25.4, 'FastBabyDIY · Nivel 06 · Alimentación y revisión final · esquema maestro'),
    (20.32, 30.48, 'Generado del netlist maestro. F1 (7,5 A lento) y SW1 (12 V/10 A) son propuestas pendientes de dimensionar y validar.'),
    (20.32, 35.56, 'Colores de cable para Fritzing/WireViz: +12V rojo oscuro · +5V rojo · GND negro · analógica amarillo · digital verde · UART azul · PWM violeta · motor naranja'),
]
for x, y, t in notes:
    items.append(f'  (text "{t}" (at {f(x)} {f(y)} 0) (effects (font (size 1.524 1.524)) (justify left bottom)) (uuid {U()}))')

used_syms = sorted(set(SYM_OF.values()))
lib = '\n'.join(lib_symbol(s) for s in used_syms)
lib += '\n' + power_lib('+12V', 'up') + '\n' + power_lib('+5V', 'up') + '\n' + power_lib('GND', 'gnd') + '\n' + power_lib('PWR_FLAG', 'flag')

sch = f'''(kicad_sch (version 20230121) (generator eeschema)
  (uuid {ROOT})
  (paper "A3")
  (title_block
    (title "FastBabyDIY · Nivel 06 · Alimentación y revisión final")
    (date "2026-12-04")
    (rev "0.1 (conceptual)")
    (company "UCLM · Escuela Politécnica de Cuenca")
    (comment 1 "Esquema maestro generado del netlist corregido")
    (comment 2 "Licencia: CERN-OHL-S-2.0")
  )
  (lib_symbols
{lib}
  )
{chr(10).join(items)}
  (sheet_instances (path "/" (page "1")))
)
'''
open(f'{OUT}/{PROJ}.kicad_sch', 'w', encoding='utf-8').write(sch)

# project library (same symbols) + lib table + project file
symlib = '(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)\n' + \
    lib.replace('"FastBabyDIY:', '"') + '\n)\n'
open(f'{OUT}/FastBabyDIY.kicad_sym', 'w', encoding='utf-8').write(symlib)
open(f'{OUT}/sym-lib-table', 'w', encoding='utf-8').write('(sym_lib_table\n  (lib (name "FastBabyDIY")(type "KiCad")(uri "${KIPRJMOD}/FastBabyDIY.kicad_sym")(options "")(descr "FastBabyDIY N06"))\n)\n')
pro = {"meta": {"filename": f"{PROJ}.kicad_pro", "version": 1},
       "schematic": {"drawing": {"default_line_thickness": 6.0, "default_text_size": 50.0}, "legacy_lib_dir": "", "legacy_lib_list": []},
       "sheets": [[ROOT, ""]], "text_variables": {}}
open(f'{OUT}/{PROJ}.kicad_pro', 'w', encoding='utf-8').write(json.dumps(pro, indent=2))
json.dump(geom, open(f'{OUT}/_geom.json', 'w', encoding='utf-8'))
print('ok', len(items), 'items')
