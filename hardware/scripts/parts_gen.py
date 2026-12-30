"""Piezas Fritzing de FastBabyDIY con estilo uniforme (SVG editables en Inkscape) y empaquetado FZPZ.
Unidades SVG: 1 unidad = 0,01 in. Pines en rejilla de 0,1 in.
"""
import os, zipfile

OUT = '/home/claude/fb/fritzing/parts'
SVG = '/home/claude/fb/fritzing/parts/svg'
os.makedirs(SVG, exist_ok=True)

FONT = "font-family=\"DejaVu Sans, Arial, sans-serif\""
INK = '#263746'       # contornos y texto
PCB = '#1f5f7a'       # placa
SILK = '#ffffff'
COL = {'12V': '#B71C1C', '5V': '#E53935', 'GND': '#222222', 'SIG': '#c8d5df', 'MOT': '#EF6C00'}


def svg(w, h, body, layer):
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:svg="http://www.w3.org/2000/svg" version="1.2" '
            f'baseProfile="tiny" width="{w/100:.2f}in" height="{h/100:.2f}in" viewBox="0 0 {w} {h}">\n'
            f'<g id="{layer}">\n{body}\n</g>\n</svg>\n')


def t(x, y, s, size=8, color=INK, anchor='start', weight='bold'):
    return f'<text x="{x}" y="{y}" {FONT} font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{s}</text>'


def screw(x, y, n, pitch=20, vertical=True):
    """terminal block body (green) with screw heads, returns svg"""
    if vertical:
        w, h = 16, n * pitch
        b = f'<rect x="{x-8}" y="{y-pitch/2}" width="{w}" height="{h}" rx="2" fill="#2e7d32" stroke="{INK}" stroke-width="1"/>'
        for i in range(n):
            cy = y + i * pitch
            b += f'<circle cx="{x}" cy="{cy}" r="5" fill="#cfd8dc" stroke="{INK}" stroke-width="0.8"/><line x1="{x-3.5}" y1="{cy}" x2="{x+3.5}" y2="{cy}" stroke="{INK}" stroke-width="1.2"/>'
    else:
        w, h = n * pitch, 16
        b = f'<rect x="{x-pitch/2}" y="{y-8}" width="{w}" height="{h}" rx="2" fill="#2e7d32" stroke="{INK}" stroke-width="1"/>'
        for i in range(n):
            cx = x + i * pitch
            b += f'<circle cx="{cx}" cy="{y}" r="5" fill="#cfd8dc" stroke="{INK}" stroke-width="0.8"/><line x1="{cx}" y1="{y-3.5}" x2="{cx}" y2="{y+3.5}" stroke="{INK}" stroke-width="1.2"/>'
    return b


def pin(cid, x, y, kind):
    return f'<circle id="{cid}pin" cx="{x}" cy="{y}" r="3.2" fill="{COL[kind]}" stroke="{INK}" stroke-width="0.8"/>'


def schematic(w, h, title, sub, pins):
    """pins: list of (cid, name, side 'L'|'R'|'T'|'B', pos, kind). Box 0.1in grid, pins 0.3in long."""
    L = 30
    x0, y0, x1, y1 = L, L, w - L, h - L
    b = f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="#FFFFC2" stroke="#840000" stroke-width="2"/>'
    b += t(w / 2, y0 + (y1 - y0) / 2 - 2, title, 11, '#840000', 'middle')
    if sub:
        b += t(w / 2, y0 + (y1 - y0) / 2 + 11, sub, 7, '#006464', 'middle', 'normal')
    for cid, name, side, pos, kind in pins:
        c = COL[kind] if kind != 'SIG' else '#840000'
        if side == 'L':
            px, py, tx, ty = 0, pos, x0, pos
            b += t(x0 + 4, pos + 3, name, 8, '#008484')
        elif side == 'R':
            px, py, tx, ty = w, pos, x1, pos
            b += t(x1 - 4, pos + 3, name, 8, '#008484', 'end')
        elif side == 'T':
            px, py, tx, ty = pos, 0, pos, y0
            b += t(pos, y0 + 11, name, 8, '#008484', 'middle')
        else:
            px, py, tx, ty = pos, h, pos, y1
            b += t(pos, y1 - 5, name, 8, '#008484', 'middle')
        b += f'<line id="{cid}pin" x1="{px}" y1="{py}" x2="{tx}" y2="{ty}" stroke="{c}" stroke-width="2"/>'
        b += f'<rect id="{cid}terminal" x="{px-0.5}" y="{py-0.5}" width="1" height="1" fill="none" stroke="none"/>'
    return svg(w, h, b, 'schematic')


def icon(label, color):
    b = (f'<rect x="4" y="4" width="92" height="92" rx="10" fill="{color}" stroke="{INK}" stroke-width="2"/>'
         + t(50, 56, label, 15, '#ffffff', 'middle'))
    return svg(100, 100, b, 'icon')


PARTS = []

# ---------------------------------------------------------------- XL4005
w, h = 230, 110
b = (f'<rect x="20" y="8" width="190" height="94" rx="6" fill="{PCB}" stroke="{INK}" stroke-width="1.6"/>'
     f'<rect x="95" y="22" width="44" height="44" rx="4" fill="#90a4ae" stroke="{INK}"/>'  # inductor
     f'<circle cx="160" cy="44" r="15" fill="#37474f" stroke="{INK}"/>'                  # capacitor
     f'<rect x="60" y="72" width="22" height="16" fill="#263238"/>'                      # IC
     f'<rect x="150" y="76" width="12" height="12" fill="#1565c0" stroke="{INK}"/><circle cx="156" cy="82" r="3" fill="#fff"/>'  # trimmer
     + screw(32, 40, 2, 30) + screw(198, 40, 2, 30)
     + t(115, 18, 'XL4005 · DC-DC', 9, SILK, 'middle') + t(135, 98, 'ajustar 5,0 V', 7, '#ffeb3b', 'middle')
     + t(44, 43, 'IN+', 7, SILK) + t(44, 73, 'IN−', 7, SILK) + t(186, 43, 'OUT+', 7, SILK, 'end') + t(186, 73, 'OUT−', 7, SILK, 'end')
     + f'<line x1="10" y1="40" x2="24" y2="40" stroke="{INK}" stroke-width="2"/><line x1="10" y1="70" x2="24" y2="70" stroke="{INK}" stroke-width="2"/>'
     + f'<line x1="206" y1="40" x2="220" y2="40" stroke="{INK}" stroke-width="2"/><line x1="206" y1="70" x2="220" y2="70" stroke="{INK}" stroke-width="2"/>'
     + pin('connector0', 10, 40, '12V') + pin('connector1', 10, 70, 'GND') + pin('connector2', 220, 40, '5V') + pin('connector3', 220, 70, 'GND'))
PARTS.append(dict(name='FB_XL4005', mid='e337ba7e-1df6-4f9e-9a65-1e4a00070001', label='U', title='XL4005 · convertidor DC-DC 5 A (FastBabyDIY)',
                  family='DC-DC Converter', bb=(w, h, b), icon=('XL4005', PCB),
                  sch=(200, 100, 'XL4005', 'DC-DC', [('connector0', 'IN+', 'L', 40, '12V'), ('connector1', 'IN−', 'L', 60, 'GND'),
                                                    ('connector2', 'OUT+', 'R', 40, '5V'), ('connector3', 'OUT−', 'R', 60, 'GND')]),
                  conns=[('connector0', 'IN+', 'Entrada +12 V'), ('connector1', 'IN−', 'Entrada GND'),
                         ('connector2', 'OUT+', 'Salida +5,0 V'), ('connector3', 'OUT−', 'Salida GND')],
                  bus=[('gnd', ['connector1', 'connector3'])],
                  desc='Módulo DC-DC XL4005. IN− y OUT− comparten masa. Ajustar la salida a 5,0 V antes de conectar. Medidas nominales 54 × 23 mm: verificar con la placa comprada.'))

# ---------------------------------------------------------------- DRV8871
# IN1/IN2 a la izquierda, potencia (VM, GND) arriba, motor (OUT1, OUT2) a la derecha
w, h = 170, 150
b = (f'<rect x="20" y="20" width="130" height="120" rx="6" fill="#1a237e" stroke="{INK}" stroke-width="1.6"/>'
     f'<rect x="70" y="70" width="30" height="30" fill="#212121"/>'
     + t(85, 64, 'DRV8871', 10, SILK, 'middle') + t(85, 118, '6,5–45 V · 3,6 A pico', 6.5, '#ffeb3b', 'middle')
     + ''.join(f'<rect x="22" y="{y-6}" width="12" height="12" fill="#212121"/><rect x="25" y="{y-3}" width="6" height="6" fill="#ffd54f"/>' for y in (80, 100))
     + t(38, 83, 'IN1', 7, SILK) + t(38, 103, 'IN2', 7, SILK)
     + screw(70, 32, 2, 20, vertical=False)
     + t(70, 52, 'VM', 7, SILK, 'middle') + t(90, 52, 'GND', 7, SILK, 'middle')
     + screw(138, 80, 2, 20)
     + t(126, 83, 'OUT1', 7, SILK, 'end') + t(126, 103, 'OUT2', 7, SILK, 'end')
     + ''.join(f'<line x1="10" y1="{y}" x2="22" y2="{y}" stroke="{INK}" stroke-width="2"/>' for y in (80, 100))
     + ''.join(f'<line x1="{x}" y1="8" x2="{x}" y2="24" stroke="{INK}" stroke-width="2"/>' for x in (70, 90))
     + ''.join(f'<line x1="148" y1="{y}" x2="160" y2="{y}" stroke="{INK}" stroke-width="2"/>' for y in (80, 100))
     + pin('connector0', 10, 80, 'SIG') + pin('connector1', 10, 100, 'SIG') + pin('connector2', 160, 80, 'MOT')
     + pin('connector3', 160, 100, 'MOT') + pin('connector4', 70, 8, '12V') + pin('connector5', 90, 8, 'GND'))
PARTS.append(dict(name='FB_DRV8871', mid='e337ba7e-1df6-4f9e-9a65-1e4a00070002', label='U', title='DRV8871 · driver de motor DC (FastBabyDIY)',
                  family='Motor Driver', bb=(w, h, b), icon=('DRV', '#1a237e'),
                  sch=(200, 140, 'DRV8871', 'driver motor', [('connector0', 'IN1', 'L', 50, 'SIG'), ('connector1', 'IN2', 'L', 70, 'SIG'),
                                                             ('connector2', 'OUT1', 'R', 60, 'MOT'), ('connector3', 'OUT2', 'R', 80, 'MOT'),
                                                             ('connector4', 'VM', 'T', 100, '12V'), ('connector5', 'GND', 'B', 100, 'GND')]),
                  conns=[('connector0', 'IN1', 'Entrada lógica IN1 (PWM)'), ('connector1', 'IN2', 'Entrada lógica IN2 (PWM)'),
                         ('connector2', 'OUT1', 'Salida 1 al motor'), ('connector3', 'OUT2', 'Salida 2 al motor'),
                         ('connector4', 'VM', 'Alimentación del motor +12 V'), ('connector5', 'GND', 'Masa común')],
                  bus=[], desc='Módulo DRV8871 (tipo Adafruit). Mismos identificadores de conector que la pieza original; corrige la etiqueta IN1/IN2 del dibujo.'))

# ---------------------------------------------------------------- Battery
w, h = 250, 150
b = (f'<rect x="10" y="20" width="200" height="120" rx="6" fill="#37474f" stroke="{INK}" stroke-width="1.6"/>'
     f'<rect x="10" y="20" width="200" height="22" rx="6" fill="#263238"/>'
     + t(110, 82, 'UP5-12', 20, SILK, 'middle') + t(110, 100, '12 V · 5 Ah · GEL', 9, '#cfd8dc', 'middle')
     + f'<rect x="196" y="32" width="18" height="14" fill="{COL["12V"]}"/><rect x="196" y="96" width="18" height="14" fill="#111"/>'
     + t(186, 44, '+', 14, '#ff8a80', 'end') + t(186, 109, '−', 14, '#cfd8dc', 'end')
     + f'<line x1="214" y1="40" x2="240" y2="40" stroke="{INK}" stroke-width="2"/><line x1="214" y1="100" x2="240" y2="100" stroke="{INK}" stroke-width="2"/>'
     + pin('connector0', 240, 40, '12V') + pin('connector1', 240, 100, 'GND'))
PARTS.append(dict(name='FB_Bateria_UP5-12', mid='e337ba7e-1df6-4f9e-9a65-1e4a00070003', label='B', title='Batería GEL Powery UP5-12 (FastBabyDIY)',
                  family='Battery', bb=(w, h, b), icon=('12V', '#37474f'),
                  sch=(120, 120, '12 V', 'UP5-12', [('connector0', '+', 'T', 60, '12V'), ('connector1', '−', 'B', 60, 'GND')]),
                  conns=[('connector0', 'B+', 'Positivo'), ('connector1', 'B−', 'Negativo')], bus=[],
                  desc='Batería de plomo GEL 12 V 5 Ah, terminales Faston 6,3 mm. Va fuera de la bandeja.'))

# ---------------------------------------------------------------- Motor
w, h = 200, 120
b = (f'<rect x="40" y="20" width="120" height="80" rx="10" fill="#b0bec5" stroke="{INK}" stroke-width="1.6"/>'
     f'<rect x="160" y="45" width="24" height="30" fill="#90a4ae" stroke="{INK}"/><rect x="184" y="56" width="12" height="8" fill="#607d8b"/>'
     f'<rect x="28" y="30" width="12" height="60" fill="#455a64"/>'
     + t(100, 58, 'QL-1', 12, INK, 'middle') + t(100, 74, 'RS390', 9, INK, 'middle')
     + f'<line x1="10" y1="40" x2="28" y2="40" stroke="{INK}" stroke-width="2"/><line x1="10" y1="80" x2="28" y2="80" stroke="{INK}" stroke-width="2"/>'
     + pin('connector0', 10, 40, 'MOT') + pin('connector1', 10, 80, 'MOT'))
PARTS.append(dict(name='FB_Motor_QL1_RS390', mid='e337ba7e-1df6-4f9e-9a65-1e4a00070004', label='M', title='Motor DC QL-1 RS390 (FastBabyDIY)',
                  family='Motor', bb=(w, h, b), icon=('M', '#607d8b'),
                  sch=(120, 120, 'M', 'RS390', [('connector0', '1', 'T', 60, 'MOT'), ('connector1', '2', 'B', 60, 'MOT')]),
                  conns=[('connector0', '1', 'Terminal 1'), ('connector1', '2', 'Terminal 2')], bus=[],
                  desc='Motor RS390 del coche QL-1. Comprobar tensión nominal y corriente de bloqueo para dimensionar cable y fusible.'))

# ---------------------------------------------------------------- Fuse holder
w, h = 180, 60
b = (f'<rect x="30" y="15" width="120" height="30" rx="12" fill="#212121" stroke="{INK}" stroke-width="1.4"/>'
     f'<rect x="72" y="8" width="36" height="20" rx="3" fill="#ffd54f" stroke="{INK}"/>' + t(90, 23, '7,5 A', 8, INK, 'middle')
     + t(90, 42, 'F', 8, SILK, 'middle')
     + f'<line x1="10" y1="30" x2="30" y2="30" stroke="{COL["12V"]}" stroke-width="3"/><line x1="150" y1="30" x2="170" y2="30" stroke="{COL["12V"]}" stroke-width="3"/>'
     + pin('connector0', 10, 30, '12V') + pin('connector1', 170, 30, '12V'))
PARTS.append(dict(name='FB_Portafusible', mid='e337ba7e-1df6-4f9e-9a65-1e4a00070005', label='F', title='Portafusible en línea + fusible 7,5 A (FastBabyDIY)',
                  family='Fuse', bb=(w, h, b), icon=('F', '#212121'),
                  sch=(130, 100, 'F', '7,5 A', [('connector0', '1', 'L', 50, '12V'), ('connector1', '2', 'R', 50, '12V')]),
                  conns=[('connector0', '1', 'Lado batería'), ('connector1', '2', 'Lado carga')], bus=[],
                  desc='Portafusible en línea para fusible de cuchilla. Valor orientativo 7,5 A lento: calcular según corriente de arranque de los motores.'))

# ---------------------------------------------------------------- Main switch
w, h = 120, 100
b = (f'<rect x="25" y="15" width="70" height="70" rx="6" fill="#212121" stroke="{INK}" stroke-width="1.4"/>'
     f'<rect x="38" y="25" width="44" height="50" rx="4" fill="#c62828" stroke="{INK}"/>' + t(60, 45, 'I', 12, SILK, 'middle') + t(60, 70, 'O', 12, SILK, 'middle')
     + f'<line x1="10" y1="35" x2="25" y2="35" stroke="{INK}" stroke-width="2"/><line x1="10" y1="65" x2="25" y2="65" stroke="{INK}" stroke-width="2"/>'
     + pin('connector0', 10, 35, '12V') + pin('connector1', 10, 65, '12V'))
PARTS.append(dict(name='FB_Interruptor_general', mid='e337ba7e-1df6-4f9e-9a65-1e4a00070006', label='SW', title='Interruptor general 12 V 10 A (FastBabyDIY)',
                  family='Switch', bb=(w, h, b), icon=('I/O', '#c62828'),
                  sch=(150, 100, 'SW', 'general', [('connector0', 'COM', 'L', 50, '12V'), ('connector1', 'NO', 'R', 50, '12V')]),
                  conns=[('connector0', 'COM', 'Común'), ('connector1', 'NO', 'Normalmente abierto')], bus=[],
                  desc='Interruptor basculante de panel, Faston 6,3 mm, 12 V 10 A mínimo.'))

# ---------------------------------------------------------------- Pushbutton
w, h = 80, 80
b = (f'<rect x="15" y="15" width="50" height="50" rx="4" fill="#37474f" stroke="{INK}" stroke-width="1.4"/>'
     f'<circle cx="40" cy="40" r="17" fill="#2e7d32" stroke="{INK}"/><circle cx="40" cy="40" r="11" fill="#43a047"/>'
     + f'<line x1="5" y1="30" x2="15" y2="30" stroke="{INK}" stroke-width="2"/><line x1="5" y1="50" x2="15" y2="50" stroke="{INK}" stroke-width="2"/>'
     + pin('connector0', 5, 30, 'SIG') + pin('connector1', 5, 50, 'GND'))
PARTS.append(dict(name='FB_Pulsador_panel', mid='e337ba7e-1df6-4f9e-9a65-1e4a00070007', label='S', title='Pulsador de panel NA (FastBabyDIY)',
                  family='Switch', bb=(w, h, b), icon=('S', '#2e7d32'),
                  sch=(130, 100, 'S', 'NA', [('connector0', '1', 'L', 50, 'SIG'), ('connector1', '2', 'R', 50, 'GND')]),
                  conns=[('connector0', '1', 'Hacia la entrada del Mega'), ('connector1', '2', 'Hacia GND')], bus=[],
                  desc='Pulsador normalmente abierto de panel, grande y adaptable. Con INPUT_PULLUP cierra a GND.'))

# ---------------------------------------------------------------- Capacitor
w, h = 70, 50
b = (f'<rect x="22" y="10" width="26" height="30" rx="8" fill="#ffb300" stroke="{INK}" stroke-width="1.2"/>' + t(35, 29, '1µ', 8, INK, 'middle')
     + f'<line x1="5" y1="25" x2="22" y2="25" stroke="{INK}" stroke-width="2"/><line x1="48" y1="25" x2="65" y2="25" stroke="{INK}" stroke-width="2"/>'
     + pin('connector0', 5, 25, 'SIG') + pin('connector1', 65, 25, 'GND'))
PARTS.append(dict(name='FB_Condensador_1uF', mid='e337ba7e-1df6-4f9e-9a65-1e4a00070008', label='C', title='Condensador 1 µF (FastBabyDIY)',
                  family='Capacitor', bb=(w, h, b), icon=('C', '#ffb300'),
                  sch=(130, 100, 'C', '1 µF', [('connector0', '1', 'L', 50, 'SIG'), ('connector1', '2', 'R', 50, 'GND')]),
                  conns=[('connector0', '1', 'Nodo de medida'), ('connector1', '2', 'GND')], bus=[],
                  desc='Condensador cerámico o de poliéster 1 µF para filtrar la medida de batería en A8.'))


def fzp(p):
    n = p['name']
    conns = ''.join(
        f'  <connector id="{cid}" name="{nm}" type="male"><description>{d}</description><views>'
        f'<breadboardView><p layer="breadboard" svgId="{cid}pin"/></breadboardView>'
        f'<schematicView><p layer="schematic" svgId="{cid}pin" terminalId="{cid}terminal"/></schematicView>'
        f'</views></connector>\n' for cid, nm, d in p['conns'])
    buses = ''.join(f'<bus id="{bid}">' + ''.join(f'<nodeMember connectorId="{m}"/>' for m in mem) + '</bus>' for bid, mem in p['bus'])
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<module fritzingVersion="1.0.0" moduleId="{p["mid"]}">\n'
            f' <version>2</version><author>FastBabyDIY · UCLM</author><title>{p["title"]}</title><label>{p["label"]}</label><date>2026-12-03</date>\n'
            f' <tags><tag>FastBabyDIY</tag><tag>{p["family"]}</tag></tags>\n'
            f' <properties><property name="family">{p["family"]}</property><property name="variant">FastBabyDIY v2</property>'
            f'<property name="license">CERN-OHL-S-2.0</property></properties>\n'
            f' <description>{p["desc"]}</description>\n'
            f' <views><iconView><layers image="icon/{n}_icon.svg"><layer layerId="icon"/></layers></iconView>'
            f'<breadboardView><layers image="breadboard/{n}_breadboard.svg"><layer layerId="breadboard"/></layers></breadboardView>'
            f'<schematicView><layers image="schematic/{n}_schematic.svg"><layer layerId="schematic"/></layers></schematicView></views>\n'
            f' <connectors>\n{conns} </connectors>\n'
            f' <buses>{buses}</buses>\n</module>\n')


for p in PARTS:
    n = p['name']
    files = {
        f'part.{n}.fzp': fzp(p),
        f'svg.breadboard.{n}_breadboard.svg': svg(*p['bb'][:2], p['bb'][2], 'breadboard'),
        f'svg.schematic.{n}_schematic.svg': schematic(*p['sch']),
        f'svg.icon.{n}_icon.svg': icon(*p['icon']),
    }
    for fn, c in files.items():
        open(f'{SVG}/{fn}', 'w').write(c)
    with zipfile.ZipFile(f'{OUT}/{n}.fzpz', 'w', zipfile.ZIP_DEFLATED) as z:
        for fn, c in files.items():
            z.writestr(fn, c)
print('piezas:', [p['name'] for p in PARTS])
