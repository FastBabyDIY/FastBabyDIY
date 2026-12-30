# Comprobaciones antes de utilizar el montaje

El diseño de origen es conceptual. Los resultados de comprobación automática recogidos en los archivos de origen no acreditan el funcionamiento físico.

## Alimentación y potencia

- Verifica la polaridad, la tensión de salida del XL4005 con un instrumento y la estrategia de alimentación del Mega. El pin 5V evita el regulador de la placa. Evita conectar simultáneamente USB y alimentación externa por 5V sin una solución verificada que impida retornos.
- Dimensiona fusible, interruptor, cables y conectores a partir de las corrientes reales de arranque y bloqueo. Los 7,5 A indicados para F1 son una propuesta.
- Comprueba la unión de masas y la separación del cableado de potencia y señal.

## Señales y movimiento

- El firmware facilitado asigna Serial1 a D19/RX1 y D18/TX1. El divisor documentado para RXD del HC-05 utiliza 1 kΩ en serie y 2 kΩ a masa.
- La medida de batería llega a A8 mediante el divisor de 51 kΩ y 20 kΩ. Comprueba valores, referencia y calibración antes de usar la lectura.
- Contrasta los sensores frontal A0/A1, izquierdo A2/A3 y derecho D7/D8 con el cableado real. Los pulsadores usan D22, D23 y D24. Los drivers usan D5/D6 y D9/D10.
- Con el vehículo inmovilizado y las ruedas elevadas, verifica dirección, STOP y rearme, pérdida de comunicación, detección de obstáculos y comportamiento ante lecturas ausentes. Los umbrales del firmware son 30 cm y 15 cm y el tiempo de control Bluetooth es 1500 ms.

## Validación física

Comprueba dimensiones y fijaciones de los módulos reales, protección de partes móviles, resistencia mecánica y comportamiento eléctrico bajo carga. Documenta resultados y riesgos con personal competente antes de cualquier uso con niños.
