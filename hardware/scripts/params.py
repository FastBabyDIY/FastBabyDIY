# Parámetros comunes de la bandeja FastBabyDIY · Nivel 06 (mm)
# Las medidas de los módulos son nominales: medir las placas reales antes de imprimir.
P = dict(
    largo=220.0, ancho=150.0, espesor=3.0,          # base
    pared_alto=32.0, pared_esp=2.0,                 # perímetro
    sep_d=6.0, sep_alto=6.0, tal_d=2.8,             # separadores M3 (taladro para rosca)
    fij_d=4.5,                                      # agujeros de fijación al coche
    boss_d=8.0,                                     # columnas de la tapa
    canal_alto=8.0, canal_esp=1.6, canal_ancho=8.0, # canales de cable
    tapa_esp=2.5, ranura_l=40.0, ranura_a=3.0,      # tapa y ventilación
    paso_cable_a=14.0, paso_cable_h=10.0,           # pasos de cable en paredes
)

# Módulos: posición (x, y) de la esquina inferior izquierda sobre la base,
# tamaño (l, a, h) y agujeros (relativos a la esquina del módulo).
MOD = {
    'U1_Mega2560': dict(x=92, y=42, l=101.6, a=53.3, h=15,
                        holes=[(13.97, 2.54), (15.24, 50.8), (66.04, 7.62),
                               (66.04, 35.56), (90.17, 50.8), (96.52, 2.54)],
                        color=(0.0, 0.45, 0.65)),
    'U2_XL4005': dict(x=12, y=112, l=54, a=23, h=18,
                      holes=[(3.5, 3.5), (50.5, 19.5)], color=(0.15, 0.35, 0.75)),
    'U4_DRV8871_izq': dict(x=14, y=62, l=25.4, a=20.3, h=10,
                           holes=[(2.5, 2.5), (22.9, 2.5)], color=(0.55, 0.1, 0.55)),
    'U5_DRV8871_der': dict(x=14, y=22, l=25.4, a=20.3, h=10,
                           holes=[(2.5, 2.5), (22.9, 2.5)], color=(0.55, 0.1, 0.55)),
    'U3_HC05': dict(x=165, y=112, l=37.3, a=15.5, h=7, holes=[], cradle=True,
                    color=(0.1, 0.35, 0.8)),
    'X1_Bornero_potencia': dict(x=14, y=88, l=40, a=12, h=12, holes=[(4, 6), (36, 6)],
                                color=(0.3, 0.6, 0.3)),
    'XR_Regleta_pasivos': dict(x=112, y=104, l=40, a=20, h=10, holes=[(4, 10), (36, 10)],
                               color=(0.85, 0.65, 0.1)),
    'X2_Conector_sensores': dict(x=200, y=50, l=10, a=36, h=10, holes=[(5, 4), (5, 32)],
                                 color=(0.3, 0.6, 0.3)),
}

# Canales de cable: (x, y, largo, orientación 'v'|'h')
CANALES = [(66, 14, 122, 'v'),      # separa potencia (izq.) de señal (der.)
           (92, 14, 101, 'h')]      # bajo el Mega, hacia pulsadores/sensores

# Pasos de cable en paredes: (pared, posición a lo largo)
PASOS = [('izq', 40), ('izq', 120), ('der', 68), ('abajo', 150)]

# Fijación al coche
FIJ = [(40, 9), (180, 9), (40, 141), (180, 141)]
