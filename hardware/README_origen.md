# FastBabyDIY · Nivel 06 · Documentación técnica

**Versión:** 0.1 · **Fecha:** 2026-12-04 · **Estado:** conceptual (no validado físicamente)
**Universidad de Castilla-La Mancha · Escuela Politécnica de Cuenca**

> No usar con niños hasta completar las pruebas físicas, eléctricas y de seguridad.

## Qué hay en cada carpeta

| Carpeta | Programa | Contenido |
|---|---|---|
| `netlist/` | — | Netlist maestro (fuente única de conexiones) y lista de materiales (BOM). |
| `kicad/` | KiCad 7/8 | Proyecto, esquema maestro, biblioteca de símbolos, PDF/SVG y comprobación de conectividad. |
| `wireviz/` | WireViz 0.4.1 + Graphviz | Cinco arneses (YAML) con extremos, pines, colores, secciones y longitudes; SVG, PNG y BOM de cable. |
| `fritzing/` | Fritzing 1.0 | Seis `.fzz` acumulativos (N01–N06), vista Breadboard sin protoboard; vistas SVG/PNG; piezas propias. |
| `fritzing/piezas_fzpz/` | Fritzing | Piezas propias listas para importar (*Parts → Import*). |
| `fritzing/piezas_svg_inkscape/` | Inkscape | SVG fuente de cada pieza (breadboard, esquema, icono), editables. |
| `freecad/` | FreeCAD 0.21/1.0 | Macro paramétrica de la bandeja y la tapa; STEP del montaje; STL para imprimir; vistas. |
| `scripts/` | Python | Generadores y comprobaciones para rehacer todo desde el netlist. |

## Cómo abrir cada parte

- **KiCad:** ejecutar `python scripts/kicad_gen.py` para regenerar el proyecto desde el netlist; después abrir `kicad/FB_N06.kicad_pro`. La biblioteca `FastBabyDIY` está incluida. Ejecutar *Inspeccionar → Comprobador de reglas eléctricas (ERC)*.
- **Fritzing:** abrir `fritzing/FB_N0X_*.fzz`. Las piezas propias van dentro de cada `.fzz`. Las piezas de serie (Arduino Mega, HC-SR04, HC-05, resistencias, LED) son las de la biblioteca *core*.
- **WireViz:** con Python, WireViz 0.4.1 y Graphviz instalados, ejecutar desde la raíz `wireviz -f pst wireviz/*.yml` para regenerar los cinco PNG, SVG y BOM TSV.
- **FreeCAD:** *Macro → Macros… → FB_N06_bandeja.FCMacro → Ejecutar*. Crea `FB_N06_bandeja.FCStd` (paramétrico, hoja «Parametros») y exporta STEP/STL en `~/FastBabyDIY_N06/`.

## Cambios respecto al .fzz original (Nivel-06-Alimentacion-y-Revision-Final.fzz)

1. Masas unidas (Mega, drivers, lógica y B−), entrada del XL4005 conectada, 5V del Mega unido al +5V.
2. HC-05 conectado (TXD → D19/RX1, RXD ← divisor R4/R5 desde D18/TX1), R5 a GND.
3. Añadidos **F1** (fusible 7,5 A) y **SW1** (interruptor general): *propuestos*, a dimensionar.
4. Asignación confirmada con el firmware cargado y el cableado físico: sensor frontal A0/A1, izquierdo A2/A3 y derecho D7/D8.
5. Sin protoboard; pieza DRV8871 con etiquetas IN1/IN2 corregidas.
6. Proyectos Fritzing N01–N06 y vistas Breadboard regenerados con el mapa confirmado; comprobación estructural de los seis proyectos: 0 errores.
7. Esquema KiCad y exportaciones PDF/SVG regenerados desde el netlist; comprobación geométrica con 0 errores y ERC de KiCad con 0 errores y 0 advertencias.
8. Los cinco arneses WireViz, sus SVG/PNG y BOM TSV regenerados con WireViz 0.4.1; comprobación del netlist con 0 discrepancias.
9. En WireViz se distinguen X2A (8 vías, lado Arduino) y X2B (12 vías, ramas a sensores); la unión entre ambos representa un punto de distribución conceptual en bandeja.

## Pendiente de verificar

- Medidas reales de XL4005, DRV8871, HC-05, bornero y conectores (la bandeja usa medidas nominales).
- Corriente de arranque/bloqueo de los motores RS390 → sección de cable y valor de F1.
- Estrategia de alimentación del Mega (por pin 5V o por VIN) y protección frente a retorno por USB.
- Confirmar físicamente el punto de distribución X2A/X2B, los conectores, calibres y longitudes de los arneses; los datos actuales son conceptuales o estimados.

## Licencias

- Hardware (Fritzing, KiCad, WireViz, FreeCAD, piezas): **CERN-OHL-S-2.0** — ver `LICENSE_hardware.txt`.
- Scripts: **GPL-3.0-or-later** — ver `LICENSE_software.txt`.
- Textos e imágenes: **CC BY-SA 4.0**.

Se distribuye sin ninguna garantía.
