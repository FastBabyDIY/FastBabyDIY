# FastBabyDIY

Documentación abierta del sistema electrónico de FastBaby, un vehículo eléctrico infantil adaptado. El proyecto organiza el montaje en seis niveles y reúne fuentes editables, firmware y documentación para su estudio y mantenimiento.

**Paquete 0.1.0-preliminar · 2026-12-30.** El diseño N06 de origen es conceptual, versión 0.1 del 2026-12-04. La fecha del paquete identifica esta recopilación. No acredita una validación física ni determina la versión instalada de la aplicación.

## Contenido

| Ruta | Contenido |
|---|---|
| [hardware](hardware/) | Diseños FreeCAD, Fritzing, KiCad, netlist, WireViz y scripts de generación. |
| [firmware/robot_arduino](firmware/robot_arduino/) | Sketch modular facilitado como el cargado en el vehículo. Abrir la carpeta completa con Arduino IDE. |
| [aplicacion](aplicacion/) | Proyecto editable de MIT App Inventor seleccionado como candidato. |
| [docs](docs/) | Guía de navegación, validación y consulta sobre tablas y arneses. |
| [LICENSES](LICENSES/) | Textos de licencia y alcance. |

## Cómo consultar el proyecto

Empieza por la seguridad y las comprobaciones documentadas en [validación](docs/validacion.md). Para el conexionado, consulta `hardware/netlist/FB_N06_netlist.csv` y contrástalo con el firmware y el montaje. Las vistas de Fritzing muestran cables, KiCad representa redes eléctricas y FreeCAD documenta la disposición mecánica.

Los scripts se conservan dentro de `hardware/scripts/` para mantener sus rutas relativas. Algunos regeneradores escriben archivos. Haz una copia de trabajo antes de ejecutarlos y consulta el README de origen en `hardware/README_origen.md`.

## Estado de la aplicación

El proyecto `FastBabyApp_final_12V.aia` declara la versión 1.1 en sus propiedades. Su correspondencia con el APK facilitado queda pendiente de comprobar. Importa el proyecto en MIT App Inventor y verifica el protocolo y las funciones antes de distribuir una compilación.

## Seguridad

El diseño requiere comprobaciones eléctricas, mecánicas y una evaluación profesional de riesgos. No utilices el vehículo con niños basándote en esta documentación. La protección física, la alimentación y el dimensionamiento se describen en [validación](docs/validacion.md).

## Licencias

Consulta [el alcance de las licencias](LICENSES/README.md). Se mantienen las atribuciones y licencias de terceros que acompañen a cada recurso.
