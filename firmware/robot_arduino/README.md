# Fast Baby - revision para Arduino Mega 2560 y DRV8871

Esta carpeta contiene una revision modular para **Arduino Mega 2560**, dos drivers
**DRV8871**, tres HC-SR04, HC-05/HC-06 y tres pulsadores. No debe utilizarse con un
L298N sin adaptar `motores.h/.cpp`: el L298N requiere pines `ENA/ENB` y su conexion
electrica no coincide con la del DRV8871.

## Protocolo Bluetooth

La aplicacion MIT App Inventor debe enviar texto ASCII terminado en `;`:

- `C;F;`, `C;L;`, `C;R;`: avance, giro a la izquierda y giro a la derecha.
- `B;`: retroceso.
- `E;`: parada simple (`S;` tambien se acepta por compatibilidad).
- `K;`: conmutación de la parada enclavada. Bloquea tanto la aplicación como
  los pulsadores físicos hasta recibir de nuevo `K;`.
- `V:1;` a `V:11;`: nivel de velocidad enviado por la aplicación.
- `V:80;` a `V:230;`: PWM directo, reservado al diagnóstico por Monitor Serie.

El firmware concede prioridad temporal a Bluetooth durante 1500 ms desde la ultima
trama valida. Al expirar este intervalo se detiene el movimiento Bluetooth y vuelven a
estar disponibles los pulsadores fisicos. Este watchdog evita mantener un movimiento
remoto si se pierde la conexion. Para una conduccion continua, la app debe retransmitir
la orden mientras permanezca seleccionada. Pulsar de nuevo el mismo botón de
dirección envía `E;` y cancela esa orden.

Con los motores alimentados directamente a 12 V, las pruebas identificaron PWM = 80
como valor mínimo de giro para avance y para los dos sentidos de giro. El firmware aplica
`VEL_MIN_EFECTIVA = 80` a cualquier orden no nula; los 11 niveles de la aplicación se
traducen a 80, 100, 120, 140, 160, 180, 190, 200, 210, 220 y 230. Para la parada se
utiliza el botón STOP, no el extremo inferior del selector.

## Asignacion de pines

| Elemento | Arduino Mega 2560 | Conexion |
|---|---:|---|
| HC-05 TXD | D19 / RX1 | Directa |
| HC-05 RXD | D18 / TX1 | Mediante divisor 1 kOhm / 2 kOhm |
| DRV8871 izquierdo IN1 / IN2 | D5 / D6 | PWM y sentido |
| DRV8871 derecho IN1 / IN2 | D9 / D10 | PWM y sentido |
| HC-SR04 frontal TRIG / ECHO | A0 / A1 | A0-A3 se usan como digitales |
| HC-SR04 izquierdo TRIG / ECHO | A2 / A3 | A0-A3 se usan como digitales |
| HC-SR04 derecho TRIG / ECHO | D7 / D8 | Sin conflicto con motores |
| Boton adelante | D22 | Boton a GND, `INPUT_PULLUP` |
| Boton derecha | D23 | Boton a GND, `INPUT_PULLUP` |
| Boton izquierda | D24 | Boton a GND, `INPUT_PULLUP` |

## Alimentacion

- Batería de 12 V -> fusible, interruptor general y entradas `VM` de ambos DRV8871.
- XL4005 ajustado a 5,0 V -> pin `5V` del Mega, HC-05/HC-06 y HC-SR04.
- HC-05 y HC-SR04 -> 5 V del Mega, cuando se empleen placas HC-05 con regulador.
- Unir siempre el negativo de bateria, GND del Mega, GND de los dos DRV8871, GND de
  sensores y GND del HC-05.
- Para D18 -> RXD del HC-05: D18 -- 1 kOhm -- nodo RXD; nodo RXD -- 2 kOhm -- GND.

## Carga y prueba

1. Mantener estos archivos dentro de la carpeta `robot_arduino` para que coincida
   con el nombre del sketch `robot_arduino.ino`.
2. Abrir `robot_arduino.ino` desde Arduino IDE.
3. Seleccionar **Herramientas > Placa > Arduino Mega or Mega 2560** y el puerto COM.
4. Abrir Monitor Serie a **115200 baudios**.
5. Emparejar el telefono con HC-05 y conectar desde la aplicacion.
6. Verificar en orden `E;`, `V:80;`, `C;F;`, `C;L;`, `C;R;` y, finalmente, los tres
   botones. Esperar mas de 1,5 s antes de probar los botones, para que expire la
   prioridad Bluetooth. Mantener el vehiculo elevado durante esta prueba inicial.

## Simulacion en Wokwi

El archivo `diagram.json` convierte esta misma carpeta en un proyecto para Wokwi. En
la simulacion, el Monitor Serie esta cableado a `Serial1` (D19 RX1 y D18 TX1), es
decir, ocupa el papel de la UART externa que en el vehiculo fisico corresponde al
HC-05. No representa el enlace radio Bluetooth: valida el protocolo, la prioridad y
el watchdog sin depender del movil.

- Los tres HC-SR04 pueden modificarse durante la ejecucion haciendo clic sobre el
  sensor y moviendo su deslizador de distancia.
- Los botones estan conectados como activos a nivel bajo; se pueden pulsar con el
  raton o con las teclas Flecha Arriba, Izquierda y Derecha.
- Los cuatro LED representan las cuatro entradas lógicas de los dos DRV8871. Su
  brillo indica el PWM aplicado, pero no sustituyen al modelo eléctrico de potencia
  del motor ni a una fuente de 12 V.
- En el Monitor Serie se pueden inyectar `V:80;`, `V:180;`, `C;F;`, `C;L;`, `C;R;`,
  `B;`, `E;` y `K;`. La orden de movimiento debe llegar antes de 1500 ms para
  conservar el control remoto.
