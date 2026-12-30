"""FastBabyDIY · Nivel 06 · netlist maestro (fuente única para KiCad, WireViz, Fritzing y BOM).

Corrige el .fzz original: une las masas, alimenta el XL4005 desde la batería,
conecta el HC-05 y añade fusible e interruptor general (marcados como propuestos).
Las asignaciones de sensores y drivers se han contrastado con el firmware cargado y el cableado físico del vehículo.
"""

# ref: (valor / modelo, descripción, nivel en que aparece, propuesto)
MASTER_COMP = {
    'U1': ('Arduino Mega 2560', 'Controlador', 1, False),
    'J1': ('HC-SR04', 'Sensor de distancia frontal', 1, False),
    'S1': ('Pulsador NA', 'Pulsador avance', 2, False),
    'S2': ('Pulsador NA', 'Pulsador derecha', 2, False),
    'S3': ('Pulsador NA', 'Pulsador izquierda', 2, False),
    'U3': ('HC-05', 'Módulo Bluetooth (Serial1)', 3, False),
    'R4': ('1 kΩ', 'Divisor TX1 → RXD (superior)', 3, False),
    'R5': ('2 kΩ', 'Divisor TX1 → RXD (inferior)', 3, False),
    'B1': ('Powery UP5-12 12 V 5 Ah', 'Batería GEL', 4, False),
    'F1': ('Fusible 7,5 A lento + portafusible', 'Protección general', 4, True),
    'SW1': ('Interruptor 12 V 10 A', 'Interruptor general', 4, True),
    'U2': ('XL4005', 'Convertidor 12 V → 5,0 V', 4, False),
    'U4': ('DRV8871', 'Driver motor izquierdo', 4, False),
    'U5': ('DRV8871', 'Driver motor derecho', 4, False),
    'M1': ('QL-1 RS390', 'Motor izquierdo', 4, False),
    'M2': ('QL-1 RS390', 'Motor derecho', 4, False),
    'J2': ('HC-SR04', 'Sensor de distancia izquierdo', 5, False),
    'J3': ('HC-SR04', 'Sensor de distancia derecho', 5, False),
    'R1': ('51 kΩ', 'Divisor de batería (superior)', 6, False),
    'R2': ('20 kΩ', 'Divisor de batería (inferior)', 6, False),
    'C1': ('1 µF', 'Filtro de la medida de batería', 6, False),
    'R3': ('330 Ω', 'Limitador del LED', 6, False),
    'D1': ('LED rojo 3 mm', 'Aviso de batería', 6, False),
}

# net: (miembros "REF.PIN", tipo de señal para color)
MASTER_NETS = {
    'VBAT':        (['B1.+', 'F1.1'], '12V'),
    'VBAT_F':      (['F1.2', 'SW1.2'], '12V'),
    '+12V':        (['SW1.1', 'U2.IN+', 'U4.VM', 'U5.VM', 'R1.1'], '12V'),
    'GND':         (['B1.-', 'U2.IN-', 'U2.OUT-', 'U1.GND', 'U3.GND', 'U4.GND', 'U5.GND',
                     'J1.GND', 'J2.GND', 'J3.GND', 'S1.2', 'S2.2', 'S3.2',
                     'R2.2', 'C1.2', 'D1.K', 'R5.2'], 'GND'),
    '+5V':         (['U2.OUT+', 'U1.5V', 'U3.VCC', 'J1.VCC', 'J2.VCC', 'J3.VCC'], '5V'),
    'VBAT_SENSE':  (['R1.2', 'R2.1', 'C1.1', 'U1.A8'], 'AN'),
    'LED_BAT':     (['U1.D26', 'R3.1'], 'DIG'),
    'LED_A':       (['R3.2', 'D1.A'], 'DIG'),
    'UART_TX_MCU': (['U1.D18/TX1', 'R4.1'], 'COM'),
    'HC05_RXD':    (['R4.2', 'R5.1', 'U3.RXD'], 'COM'),
    'UART_RX_MCU': (['U1.D19/RX1', 'U3.TXD'], 'COM'),
    'IN1_IZQ':     (['U1.D5', 'U4.IN1'], 'PWM'),
    'IN2_IZQ':     (['U1.D6', 'U4.IN2'], 'PWM'),
    'IN1_DER':     (['U1.D9', 'U5.IN1'], 'PWM'),
    'IN2_DER':     (['U1.D10', 'U5.IN2'], 'PWM'),
    'M1_A':        (['U4.OUT1', 'M1.1'], 'MOT'),
    'M1_B':        (['U4.OUT2', 'M1.2'], 'MOT'),
    'M2_A':        (['U5.OUT1', 'M2.1'], 'MOT'),
    'M2_B':        (['U5.OUT2', 'M2.2'], 'MOT'),
    'TRIG_FR':     (['U1.A0', 'J1.TRIG'], 'DIG'),
    'ECHO_FR':     (['U1.A1', 'J1.ECHO'], 'DIG'),
    'TRIG_IZQ':    (['U1.A2', 'J2.TRIG'], 'DIG'),
    'ECHO_IZQ':    (['U1.A3', 'J2.ECHO'], 'DIG'),
    'TRIG_DER':    (['U1.D7', 'J3.TRIG'], 'DIG'),
    'ECHO_DER':    (['U1.D8', 'J3.ECHO'], 'DIG'),
    'BTN_AVANCE':  (['U1.D22', 'S1.1'], 'DIG'),
    'BTN_DER':     (['U1.D23', 'S2.1'], 'DIG'),
    'BTN_IZQ':     (['U1.D24', 'S3.1'], 'DIG'),
}

# pines sin conexión intencionada
MASTER_NC = ['U1.VIN', 'U1.3V3', 'U3.STATE', 'U3.EN']

# The level diagrams are cumulative. FASTBABY_LEVEL selects the endpoint while
# preserving the master pin assignments above as the single source of truth.
import os
LEVEL = int(os.environ.get('FASTBABY_LEVEL', '6'))
if LEVEL not in range(1, 7):
    raise ValueError('FASTBABY_LEVEL debe estar entre 1 y 6')
COMP = {ref: row for ref, row in MASTER_COMP.items() if row[2] <= LEVEL}
NETS = {
    name: ([member for member in members if member.split('.', 1)[0] in COMP], kind)
    for name, (members, kind) in MASTER_NETS.items()
}
NETS = {name: (members, kind) for name, (members, kind) in NETS.items() if len(members) >= 2}
NC = [member for member in MASTER_NC if member.split('.', 1)[0] in COMP]

COLORS = {  # convención de la guía
    '12V': '#B71C1C', '5V': '#E53935', 'GND': '#000000', 'AN': '#B8860B',
    'DIG': '#2E7D32', 'COM': '#1565C0', 'PWM': '#6A1B9A', 'MOT': '#EF6C00',
}


def pins_of(ref):
    out = []
    for n, (mem, _) in NETS.items():
        for m in mem:
            r, p = m.split('.', 1)
            if r == ref:
                out.append((p, n))
    for m in NC:
        r, p = m.split('.', 1)
        if r == ref:
            out.append((p, None))
    return out


def check():
    seen = {}
    for n, (mem, _) in NETS.items():
        assert len(mem) >= 2, n
        for m in mem:
            assert m not in seen, f'{m} en {seen.get(m)} y {n}'
            seen[m] = n
            assert m.split('.')[0] in COMP, m
    for ref in COMP:
        assert any(m.startswith(ref + '.') for m in seen), f'{ref} sin conexiones'
    return len(seen)


if __name__ == '__main__':
    print('pines conectados:', check(), '· redes:', len(NETS), '· componentes:', len(COMP))
