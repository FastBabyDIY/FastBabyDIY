"""Une los cinco arneses WireViz y comprueba que reproducen las redes del netlist maestro."""
import sys, yaml, glob, collections, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from netlist import NETS

# connector pin label -> netlist pin (component terminals)
COMPMAP = {
    'B1': {'+': 'B1.+', '-': 'B1.-'}, 'F1': {'IN': 'F1.1', 'OUT': 'F1.2'}, 'SW1': {'COM': 'SW1.1', 'NO': 'SW1.2'},
    'U2': {'IN+': 'U2.IN+', 'IN-': 'U2.IN-', 'OUT+': 'U2.OUT+', 'OUT-': 'U2.OUT-'},
    'U4': {k: 'U4.' + k for k in ('VM', 'GND', 'IN1', 'IN2', 'OUT1', 'OUT2')},
    'U5': {k: 'U5.' + k for k in ('VM', 'GND', 'IN1', 'IN2', 'OUT1', 'OUT2')},
    'M1': {'1': 'M1.1', '2': 'M1.2'}, 'M2': {'1': 'M2.1', '2': 'M2.2'},
    'S1': {'1': 'S1.1', '2': 'S1.2'}, 'S2': {'1': 'S2.1', '2': 'S2.2'}, 'S3': {'1': 'S3.1', '2': 'S3.2'},
    'J1': {k: 'J1.' + k for k in ('VCC', 'TRIG', 'ECHO', 'GND')},
    'J2': {k: 'J2.' + k for k in ('VCC', 'TRIG', 'ECHO', 'GND')},
    'J3': {k: 'J3.' + k for k in ('VCC', 'TRIG', 'ECHO', 'GND')},
    'U1': {'5V': 'U1.5V', 'GND': 'U1.GND', 'A8': 'U1.A8', 'D26': 'U1.D26', 'D18/TX1': 'U1.D18/TX1',
           'D19/RX1': 'U1.D19/RX1', 'D6': 'U1.D6', 'D5': 'U1.D5', 'D10': 'U1.D10', 'D9': 'U1.D9', 'D7': 'U1.D7',
           'D8': 'U1.D8', 'A0': 'U1.A0', 'A1': 'U1.A1', 'A2': 'U1.A2', 'A3': 'U1.A3',
           'D22': 'U1.D22', 'D23': 'U1.D23', 'D24': 'U1.D24'},
    'U3': {'RXD': 'U3.RXD', 'TXD': 'U3.TXD', 'GND': 'U3.GND', 'VCC': 'U3.VCC'},
}
# passive boards / distribution: internal connections (node groups)
INTERNAL = [
    # XL4005: IN- y OUT- son la misma masa en el módulo
    ['U2.IN-', 'U2.OUT-'],
    # bornero X1: barras +12V y GND
    ['X1:+12V_a', 'X1:+12V_b', 'X1:+12V_c', 'X1:+12V_d'],
    ['X1:GND_a', 'X1:GND_b', 'X1:GND_c', 'X1:GND_d', 'X1:GND_e'],
    # XD (H1) es el mismo conector que XR (H5)
    ['XD:+12V', 'XR:+12V', 'R1.1'], ['XD:GND', 'XR:GND', 'R2.2', 'C1.2', 'D1.K', 'R5.2'],
    ['XR:VBAT_SENSE', 'R1.2', 'R2.1', 'C1.1'], ['XR:LED_BAT', 'R3.1'], ['R3.2', 'D1.A'],
    ['XR:UART_TX_MCU', 'R4.1'], ['XR:HC05_RXD', 'R4.2', 'R5.1'],
    # X2A (8 vías, lado Arduino) y X2B (12 vías, ramas a sensores) son los dos
    # extremos lógicos del punto de distribución en bandeja; su montaje real
    # debe confirmarse antes de usarlo como documentación de fabricación.
    ['X2A:+5V', 'X2B:FR_VCC', 'X2B:IZ_VCC', 'X2B:DE_VCC'],
    ['X2A:GND', 'X2B:FR_GND', 'X2B:IZ_GND', 'X2B:DE_GND'],
    ['X2A:FR_TRIG', 'X2B:FR_TRIG'], ['X2A:FR_ECHO', 'X2B:FR_ECHO'],
    ['X2A:IZ_TRIG', 'X2B:IZ_TRIG'], ['X2A:IZ_ECHO', 'X2B:IZ_ECHO'],
    ['X2A:DE_TRIG', 'X2B:DE_TRIG'], ['X2A:DE_ECHO', 'X2B:DE_ECHO'],
    # XP: pass-through (mismo nombre a ambos lados)
]

P = {}
def f(a):
    P.setdefault(a, a)
    while P[a] != a:
        P[a] = P[P[a]]; a = P[a]
    return a
def u(a, b): P[f(a)] = f(b)

def node(conn, label):
    if conn in COMPMAP:
        return COMPMAP[conn][str(label)]
    return f'{conn}:{label}'

wires = 0
for fn in sorted(glob.glob(os.path.join(ROOT, 'wireviz', 'H*.yml'))):
    y = yaml.safe_load(open(fn))
    con = y['connectors']
    for cs in y['connections']:
        # cs = [ {A: [pins]}, {W: [wires]}, {B: [pins]} ]
        (a, ap), (w, wp), (b, bp) = [list(d.items())[0] for d in cs]
        for i in range(len(wp)):
            la = con[a]['pinlabels'][ap[i] - 1]
            lb = con[b]['pinlabels'][bp[i] - 1]
            u(node(a, la), node(b, lb)); wires += 1
for grp in INTERNAL:
    for x in grp[1:]:
        u(grp[0], x)

errors = []
roots = collections.defaultdict(set)
allpins = {m for mem, _ in NETS.values() for m in mem}
for m in allpins:
    roots[f(m)].add(m)
for n, (mem, _) in NETS.items():
    if set(mem) not in roots.values():
        hit = [sorted(v) for v in roots.values() if v & set(mem)]
        errors.append(f'{n}: esperado {sorted(mem)} -> {hit}')
print('hilos:', wires, '· ERRORES:', len(errors))
for e in errors: print('  -', e)
