"""Render compact level schematics in the published Level 06 visual style."""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch, Polygon
from netlist import LEVEL, NETS, COLORS

W, H = 370, 420
SYM, FILL, PIN, REF, INK = '#840000', '#FFFFC2', '#008484', '#006464', '#111111'
COLOR = {name: COLORS[key] for name, key in {
    '12V': '12V', '5V': '5V', 'GND': 'GND', 'AN': 'AN', 'DIG': 'DIG',
    'COM': 'COM', 'PWM': 'PWM', 'MOT': 'MOT'
}.items()}
LEVEL_NAMES = {
    1: 'Sensor frontal', 2: 'Pulsadores físicos', 3: 'Comunicación Bluetooth',
    4: 'Motores y alimentación', 5: 'Sensores laterales'
}
NET_TYPE = {name: kind for name, (_, kind) in NETS.items()}
NET_TYPE.update({'12V': '12V'})
fig = plt.figure(figsize=(W / 25.4, H / 25.4))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis('off')


def txt(x, y, s, size=1.7, color=INK, ha='left', va='center', weight='normal', rot=0):
    ax.text(x, y, s, fontsize=size * 2.45, color=color, ha=ha, va=va,
            family='DejaVu Sans', fontweight=weight, rotation=rot)


def color_for(net):
    return COLOR.get(NET_TYPE.get(net, 'DIG'), COLOR['DIG'])


def wire(points, net, lw=1.35):
    ax.plot([p[0] for p in points], [p[1] for p in points], color=color_for(net),
            lw=lw, solid_capstyle='round', solid_joinstyle='round', zorder=3)


def route(p1, p2, net, lane_x=None, lane_y=None, label=None, label_at=None):
    x1, y1 = p1; x2, y2 = p2
    if lane_y is not None:
        points = [p1, (x1, lane_y), (x2, lane_y), p2]
    elif lane_x is not None:
        points = [p1, (lane_x, y1), (lane_x, y2), p2]
    elif abs(y1 - y2) < 0.6:
        points = [p1, p2]
    else:
        mid = (x1 + x2) / 2
        points = [p1, (mid, y1), (mid, y2), p2]
    wire(points, net)
    if label:
        x, y = label_at if label_at else points[0]
        txt(x, y - 2.8, label, 1.25, color_for(net), ha='left', va='bottom')


def dot(x, y, net, r=1.15):
    ax.add_patch(Circle((x, y), r, fc=color_for(net), ec=color_for(net), zorder=6))


def power_up(x, y, label, net):
    c = color_for(net)
    wire([(x, y + 5), (x, y)], net, 1.2)
    ax.add_patch(Polygon([(x, y), (x - 2.0, y + 3.0), (x + 2.0, y + 3.0)],
                         closed=True, fill=False, ec=c, lw=1.2, zorder=5))
    txt(x, y - 3.1, label, 1.45, c, ha='center', va='bottom', weight='bold')


def ground(x, y):
    wire([(x, y - 5), (x, y)], 'GND', 1.2)
    ax.plot([x - 3.0, x + 3.0], [y, y], color=INK, lw=1.2, zorder=5)
    ax.plot([x - 2.1, x + 2.1], [y + 1.8, y + 1.8], color=INK, lw=1.2, zorder=5)
    ax.plot([x - 1.1, x + 1.1], [y + 3.6, y + 3.6], color=INK, lw=1.2, zorder=5)


def module(ref, value, cx, cy, w, h, pin_specs, center_label=None):
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, fc=FILL, ec=SYM, lw=1.05, zorder=2))
    txt(cx - w / 2, cy - h / 2 - 3.4, ref, 1.65, REF, va='bottom')
    txt(cx - w / 2, cy + h / 2 + 3.8, value, 1.5, PIN, va='top')
    if center_label:
        txt(cx, cy, center_label, 1.65, SYM, ha='center', va='center', weight='bold')
    out = {}
    for name, side, offset in pin_specs:
        if side == 'L':
            p = (cx - w / 2, cy + offset)
            ax.plot([p[0], p[0] + 3.0], [p[1], p[1]], color=SYM, lw=0.75, zorder=4)
            txt(p[0] + 3.5, p[1], name, 1.35, SYM, ha='left')
        elif side == 'R':
            p = (cx + w / 2, cy + offset)
            ax.plot([p[0] - 3.0, p[0]], [p[1], p[1]], color=SYM, lw=0.75, zorder=4)
            txt(p[0] - 3.5, p[1], name, 1.35, SYM, ha='right')
        elif side == 'T':
            p = (cx + offset, cy - h / 2)
            ax.plot([p[0], p[0]], [p[1], p[1] + 3.0], color=SYM, lw=0.75, zorder=4)
            txt(p[0], p[1] + 3.4, name, 1.3, SYM, ha='center', va='top')
        else:
            p = (cx + offset, cy + h / 2)
            ax.plot([p[0], p[0]], [p[1] - 3.0, p[1]], color=SYM, lw=0.75, zorder=4)
            txt(p[0], p[1] - 3.4, name, 1.3, SYM, ha='center', va='bottom')
        out[name] = p
    return out


def draw_mega(cx, cy):
    if LEVEL == 1:
        left, right, h = [], [('A0', -5), ('A1', 5)], 72
    elif LEVEL == 2:
        left, right, h = [('D22', -25), ('D23', -15), ('D24', -5)], [('A0', -5), ('A1', 5)], 94
    elif LEVEL == 3:
        left, right, h = [('D19/RX1', -39), ('D18/TX1', -29), ('D22', 10), ('D23', 20), ('D24', 30)], [('A0', -5), ('A1', 5)], 116
    elif LEVEL == 4:
        left, right, h = [('D19/RX1', -52), ('D18/TX1', -42), ('D22', 10), ('D23', 20), ('D24', 30)], [('D5', -53), ('D6', -45), ('D9', -37), ('D10', -29), ('A0', -7), ('A1', 1)], 126
    else:
        left, right, h = [('D19/RX1', -53), ('D18/TX1', -43), ('D22', 15), ('D23', 25), ('D24', 35)], [('D5', -57), ('D6', -49), ('D9', -41), ('D10', -33), ('A0', -15), ('A1', -7), ('A2', 15), ('A3', 23), ('D7', 43), ('D8', 51)], 132
    w = 82
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, fc=FILL, ec=SYM, lw=1.15, zorder=2))
    txt(cx - w / 2, cy - h / 2 - 4.0, 'U1', 1.7, REF, va='bottom')
    txt(cx, cy, 'Arduino\nMega 2560', 2.05, REF, ha='center', va='center', weight='bold')
    pins = {}
    for name, off in left:
        p = (cx - w / 2, cy + off); pins[name] = p
        txt(p[0] + 3.2, p[1], name.split('/')[0], 1.35, SYM, ha='left')
    for name, off in right:
        p = (cx + w / 2, cy + off); pins[name] = p
        txt(p[0] - 3.2, p[1], name, 1.35, SYM, ha='right')
    pins['5V'] = (cx, cy - h / 2)
    pins['GND'] = (cx, cy + h / 2)
    txt(cx, pins['5V'][1] + 3, '5V', 1.35, SYM, ha='center', va='top')
    txt(cx, pins['GND'][1] - 3, 'GND', 1.35, SYM, ha='center', va='bottom')
    return pins


def draw_sensor(ref, cx, cy, role):
    return module(ref, f'HC-SR04 · {role}', cx, cy, 52, 29,
                  [('VCC', 'T', 0), ('TRIG', 'L', -3.4), ('ECHO', 'L', 3.4), ('GND', 'B', 0)], 'HC-SR04')


def draw_hc05(cx, cy):
    return module('U3', 'HC-05 · Serial1', cx, cy, 58, 42,
                  [('VCC', 'T', 0), ('GND', 'B', 0), ('STATE', 'L', -7), ('EN', 'L', 7),
                   ('TXD', 'R', -5), ('RXD', 'R', 5)], 'HC-05')


def draw_driver(ref, cx, cy, side):
    return module(ref, '', cx, cy, 48, 30,
                  [('IN1', 'L', -4.4), ('IN2', 'L', 4.4), ('OUT1', 'R', -4.4), ('OUT2', 'R', 4.4),
                   ('VM', 'T', 0), ('GND', 'B', 0)], 'DRV8871')


def draw_resistor(ref, cx, cy, val):
    ax.add_patch(Rectangle((cx - 3.2, cy - 6.5), 6.4, 13, fc='white', ec=SYM, lw=1.0, zorder=4))
    ax.plot([cx, cx], [cy - 10, cy - 6.5], color=SYM, lw=0.9)
    ax.plot([cx, cx], [cy + 6.5, cy + 10], color=SYM, lw=0.9)
    txt(cx + 5, cy - 2, ref, 1.4, REF, va='bottom')
    txt(cx + 5, cy + 3, val, 1.35, PIN, va='top')
    return (cx, cy - 10), (cx, cy + 10)


def draw_fuse(cx, cy):
    ax.add_patch(FancyBboxPatch((cx - 12, cy - 4.5), 24, 9,
                                boxstyle='round,pad=0.15,rounding_size=4.2',
                                fc=FILL, ec=SYM, lw=1.0, zorder=4))
    txt(cx, cy, 'F', 1.5, SYM, ha='center', va='center', weight='bold')
    txt(cx, cy - 7, 'F1', 1.5, REF, ha='center', va='bottom', weight='bold')
    return (cx - 12, cy), (cx + 12, cy)


def draw_switch(cx, cy):
    p1, p2 = (cx - 10, cy), (cx + 10, cy)
    ax.add_patch(Circle(p1, 0.9, fc='white', ec=SYM, lw=0.9, zorder=5))
    ax.add_patch(Circle(p2, 0.9, fc='white', ec=SYM, lw=0.9, zorder=5))
    ax.plot([p1[0], cx + 1], [p1[1], cy - 5], color=SYM, lw=1.2, zorder=5)
    txt(cx, cy - 9, 'SW1', 1.5, REF, ha='center', va='bottom', weight='bold')
    txt(cx, cy + 8, 'Interruptor general', 1.3, PIN, ha='center', va='top')
    return p1, p2


def draw_battery(cx, cy):
    # Compact two-cell battery symbol with positive/negative output terminals.
    ax.plot([cx - 8, cx + 8], [cy - 5, cy - 5], color=SYM, lw=1.0)
    ax.plot([cx - 5, cx + 5], [cy, cy], color=SYM, lw=1.7)
    ax.plot([cx - 8, cx + 8], [cy + 5, cy + 5], color=SYM, lw=1.0)
    ax.plot([cx, cx], [cy - 12, cy - 5], color=SYM, lw=1.0)
    ax.plot([cx, cx], [cy + 5, cy + 12], color=SYM, lw=1.0)
    txt(cx + 4, cy - 11, '+', 1.3, SYM, weight='bold')
    txt(cx - 16, cy - 17, 'B1', 1.6, REF, weight='bold')
    txt(cx - 16, cy + 18, 'UP5-12 · 12 V / 5 Ah GEL', 1.35, PIN, va='top')
    return (cx, cy - 12), (cx, cy + 12)


def draw_motor(ref, cx, cy, side):
    ax.add_patch(Circle((cx, cy), 8, fc=FILL, ec=SYM, lw=1.0, zorder=4))
    txt(cx, cy, 'M', 2.0, SYM, ha='center', va='center', weight='bold')
    ax.plot([cx - 12, cx - 8], [cy - 4, cy - 4], color=SYM, lw=0.9)
    ax.plot([cx - 12, cx - 8], [cy + 4, cy + 4], color=SYM, lw=0.9)
    ax.plot([cx + 8, cx + 12], [cy, cy], color=SYM, lw=0.9)
    txt(cx + 11, cy - 5, ref, 1.5, REF, weight='bold')
    txt(cx + 11, cy + 5, f'QL-1 RS390 · {side}', 1.25, PIN)
    return (cx - 12, cy - 4), (cx - 12, cy + 4)


def draw_button(ref, cx, cy, role):
    top, bottom = (cx, cy - 7), (cx, cy + 7)
    ax.add_patch(Circle(top, 0.9, fc='white', ec=SYM, lw=0.9, zorder=5))
    ax.add_patch(Circle(bottom, 0.9, fc='white', ec=SYM, lw=0.9, zorder=5))
    ax.plot([cx - 2, cx - 4.5], [cy + 5.3, cy - 3.3], color=SYM, lw=1.0)
    ax.plot([cx - 6.8, cx - 6.8], [cy - 2, cy + 2], color=SYM, lw=0.8)
    txt(cx + 5, cy - 1.5, ref, 1.4, REF, weight='bold')
    txt(cx + 5, cy + 4, f'Pulsador NA · {role}', 1.18, PIN)
    return top, bottom


def frame_and_footer():
    ax.add_patch(Rectangle((5, 5), W - 10, H - 10, fill=False, ec=SYM, lw=0.85))
    ax.add_patch(Rectangle((10, 10), W - 20, H - 20, fill=False, ec=SYM, lw=0.5))
    for i in range(8):
        x = 10 + (i + 0.5) * (W - 20) / 8
        txt(x, 8.5, str(i + 1), 0.95, SYM, ha='center')
        txt(x, H - 7, str(i + 1), 0.95, SYM, ha='center')
    for i, row in enumerate('ABCDEF'):
        y = 10 + (i + 0.5) * (H - 20) / 6
        txt(7.5, y, row, 0.95, SYM, ha='center')
        txt(W - 7.5, y, row, 0.95, SYM, ha='center')
    tb = (W - 10 - 145, H - 10 - 39)
    ax.add_patch(Rectangle(tb, 145, 39, fill=False, ec=SYM, lw=0.65))
    for dy in (9.75, 19.5, 29.25):
        ax.plot([tb[0], tb[0] + 145], [tb[1] + dy, tb[1] + dy], color=SYM, lw=0.45)
    txt(tb[0] + 3, tb[1] + 4.9, f'FastBabyDIY · {LEVEL:02d} · {LEVEL_NAMES[LEVEL]}', 1.8, '#006F80', va='center', weight='bold')
    txt(tb[0] + 3, tb[1] + 14.6, 'Esquema eléctrico · referencia FastBabyDIY', 1.45, INK)
    txt(tb[0] + 3, tb[1] + 24.3, 'Firmware + netlist · revisión 2026-12-05', 1.4, INK)
    txt(tb[0] + 3, tb[1] + 34, 'UCLM · Escuela Politécnica de Cuenca · Id: 1/1', 1.15, INK)
    txt(15, 384, 'CLASES DE SEÑAL', 1.65, SYM, weight='bold')
    legend = [('+12V', '12V'), ('+5V', '5V'), ('GND', 'GND'), ('Analógica', 'AN'),
              ('Digital', 'DIG'), ('UART', 'COM'), ('PWM', 'PWM'), ('Motor', 'MOT')]
    for i, (name, ckey) in enumerate(legend):
        row, col = divmod(i, 4)
        x, y = 20 + col * 48, 392 + row * 7
        ax.plot([x, x + 11], [y, y], color=COLOR[ckey], lw=1.6)
        txt(x + 14, y, name, 1.15, INK)
    txt(20, 407, 'Las etiquetas de red con igual nombre representan la misma conexión eléctrica.', 1.05, '#1565C0')


def create_level():
    frame_and_footer()
    txt(18, 15, f'FastBabyDIY · {LEVEL:02d} · {LEVEL_NAMES[LEVEL]}',
        1.95, '#006F80', weight='bold')
    txt(18, 22, 'Esquema eléctrico · conexiones según firmware y netlist de referencia',
        1.4, INK)
    # Compact, cumulative composition. All coordinates are kept inside the
    # drawing field above the common title block and signal legend.
    positions = {
        1: (150, 205, 275, 205),
        2: (160, 195, 290, 195),
        3: (170, 195, 295, 195),
        4: (160, 210, 295, 235),
        5: (160, 210, 295, 185),
    }
    mx, my, sx, front_y = positions[LEVEL]
    u1 = draw_mega(mx, my)

    j1 = draw_sensor('J1', sx, front_y, 'frontal')
    route(u1['A0'], j1['TRIG'], 'TRIG_FR', lane_x=222 if LEVEL >= 4 else 220)
    route(u1['A1'], j1['ECHO'], 'ECHO_FR', lane_x=228 if LEVEL >= 4 else 226)
    power_up(j1['VCC'][0], j1['VCC'][1] - 5, '+5V', '+5V')
    ground(j1['GND'][0], j1['GND'][1] + 5)

    if LEVEL < 4:
        power_up(u1['5V'][0], u1['5V'][1] - 5, '+5V', '+5V')
        ground(u1['GND'][0], u1['GND'][1] + 5)
    else:
        # Battery -> fuse -> main switch -> XL4005, with a regulated 5 V rail.
        bpos, bneg = draw_battery(35, 78)
        f1a, f1b = draw_fuse(78, 66)
        sw1a, sw1b = draw_switch(120, 66)
        u2 = module('U2', 'XL4005 · 12 V → 5 V', 179, 78, 54, 32,
                    [('IN+', 'L', -6), ('IN−', 'L', 6), ('OUT+', 'R', -6), ('OUT−', 'R', 6)], 'XL4005')
        wire([bpos, (bpos[0], 66), f1a], '12V')
        wire([f1b, sw1a], '12V')
        wire([sw1b, (138, 66), (138, u2['IN+'][1]), u2['IN+']], '12V')
        txt(120, 82, 'VBAT_F', 1.2, COLOR['12V'], ha='center')
        wire([bneg, (52, bneg[1]), (52, u2['IN−'][1]), u2['IN−']], 'GND')
        ground(52, u2['IN−'][1] + 4)
        ground(u2['OUT−'][0], u2['OUT−'][1] + 5)
        wire([u2['OUT+'], (208, u2['OUT+'][1]), (208, u1['5V'][1] - 12),
              (u1['5V'][0], u1['5V'][1] - 12), u1['5V']], '+5V')
        txt(201, 111, '5,0 V', 1.2, COLOR['5V'], ha='right')

    # HC-05 UART, including the receive-side 1 kΩ / 2 kΩ divider.
    if LEVEL >= 3:
        u3 = draw_hc05(50, 177 if LEVEL >= 4 else 170)
        power_up(u3['VCC'][0], u3['VCC'][1] - 5, '+5V', '+5V')
        ground(u3['GND'][0], u3['GND'][1] + 5)
        for key in ('STATE', 'EN'):
            x, y = u3[key]
            ax.plot([x - 1.2, x + 1.2], [y - 1.2, y + 1.2], color='#0000C8', lw=0.9)
            ax.plot([x - 1.2, x + 1.2], [y + 1.2, y - 1.2], color='#0000C8', lw=0.9)
        route(u3['TXD'], u1['D19/RX1'], 'UART_RX_MCU', lane_x=103)
        r4a, r4b = draw_resistor('R4', 95, 202 if LEVEL >= 4 else 196, '1 kΩ')
        r5a, r5b = draw_resistor('R5', 95, 230 if LEVEL >= 4 else 224, '2 kΩ')
        route(u1['D18/TX1'], r4a, 'UART_TX_MCU', lane_x=115)
        node_y = r4b[1]
        wire([r4b, (r4b[0], r5a[1]), r5a], 'HC05_RXD')
        wire([(r4b[0], node_y), (88, node_y), (88, u3['RXD'][1]), u3['RXD']], 'HC05_RXD')
        dot(r4b[0], node_y, 'HC05_RXD')
        ground(r5b[0], r5b[1] + 5)

    # Motor drivers and motors.
    if LEVEL >= 4:
        d4 = draw_driver('U4', 246, 57, 'izquierdo')
        d5 = draw_driver('U5', 246, 107, 'derecho')
        m1a, m1b = draw_motor('M1', 310, 57, 'izquierdo')
        m2a, m2b = draw_motor('M2', 310, 107, 'derecho')
        wire([d4['OUT1'], (288, d4['OUT1'][1]), m1a], 'M1_A')
        wire([d4['OUT2'], (288, d4['OUT2'][1]), m1b], 'M1_B')
        wire([d5['OUT1'], (288, d5['OUT1'][1]), m2a], 'M2_A')
        wire([d5['OUT2'], (288, d5['OUT2'][1]), m2b], 'M2_B')
        for pin, target, net, lane in [('D5', d4['IN1'], 'IN1_IZQ', 212),
                                       ('D6', d4['IN2'], 'IN2_IZQ', 216),
                                       ('D9', d5['IN1'], 'IN1_DER', 220),
                                       ('D10', d5['IN2'], 'IN2_DER', 224)]:
            route(u1[pin], target, net, lane_x=lane)
        for driver in (d4, d5):
            ground(driver['GND'][0], driver['GND'][1] + 5)
            power_up(driver['VM'][0], driver['VM'][1] - 5, '+12V', '+12V')
        txt(235, 27, 'MOTORES · DRV8871', 1.65, SYM, weight='bold')

    # Physical controls, connected to the firmware INPUT_PULLUP pins.
    if LEVEL >= 2:
        button_y = 330 if LEVEL >= 4 else 310 if LEVEL == 3 else 300
        txt(130, button_y - 25, 'PULSADORES · INPUT_PULLUP', 1.55, SYM, weight='bold')
        bx = [130, 185, 240]
        roles = [('S1', 'avance', 'BTN_AVANCE', 'D22'),
                 ('S2', 'derecha', 'BTN_DER', 'D23'),
                 ('S3', 'izquierda', 'BTN_IZQ', 'D24')]
        for i, (ref, role, net, pin) in enumerate(roles):
            top, bottom = draw_button(ref, bx[i], button_y, role)
            sig = u1[pin]
            lane_y = button_y - 22 + i * 7
            lane_x = 111 + i * 7 if LEVEL >= 3 else 105 + i * 7
            wire([sig, (lane_x, sig[1]), (lane_x, lane_y), (top[0], lane_y), top], net)
            ground(bottom[0], bottom[1] + 5)

    if LEVEL == 5:
        j2 = draw_sensor('J2', sx, 240, 'izquierdo')
        j3 = draw_sensor('J3', sx, 305, 'derecho')
        for pin, target, lane in [('A2', j2['TRIG'], 234), ('A3', j2['ECHO'], 240),
                                  ('D7', j3['TRIG'], 246), ('D8', j3['ECHO'], 252)]:
            route(u1[pin], target, f'{pin}_SENSOR', lane_x=lane)
        for sensor in (j2, j3):
            power_up(sensor['VCC'][0], sensor['VCC'][1] - 5, '+5V', '+5V')
            ground(sensor['GND'][0], sensor['GND'][1] + 5)

    out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'niveles', f'N{LEVEL:02d}')
    os.makedirs(out_dir, exist_ok=True)
    for ext in ('pdf', 'svg'):
        fig.savefig(os.path.join(out_dir, f'FastBabyDIY_N{LEVEL:02d}_esquematico.{ext}'))
    fig.savefig(os.path.join(out_dir, f'FastBabyDIY_N{LEVEL:02d}_esquematico.png'), dpi=180)
    print('generado', LEVEL, out_dir)


if LEVEL in range(1, 6):
    create_level()
else:
    raise ValueError('Este render genera los niveles 01–05')
