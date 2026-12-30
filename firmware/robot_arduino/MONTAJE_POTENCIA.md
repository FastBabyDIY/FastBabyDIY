# Montaje físico de potencia: batería, XL4005, DRV8871 y motores

> Wokwi valida las señales lógicas D5/D6/D9/D10 mediante LED, pero no modela la
> corriente, los transitorios ni el par de los motores. Este montaje se realiza
> en el vehículo físico.

## Esquema eléctrico de alto nivel

```text
 BATERÍA 12 V (+)
       |
       +-- fusible -- interruptor general --+--> VM DRV8871 izquierdo
                                             +--> VM DRV8871 derecho
                                             +--> IN+ XL4005

 BATERÍA 12 V (-) --------------------------+--> GND DRV8871 izquierdo
                                             +--> GND DRV8871 derecho
                                             +--> IN- y OUT- XL4005
                                             +--> GND Arduino Mega
                                             +--> GND HC-05 y HC-SR04

 XL4005 OUT+ (ajustado a 5,0 V) ------------> pin 5V Arduino Mega
                                             +--> VCC HC-05/HC-06
                                             +--> VCC de los tres HC-SR04

 Mega D5 / D6 ------------------------------> IN1 / IN2 DRV8871 izquierdo
 Mega D9 / D10 -----------------------------> IN1 / IN2 DRV8871 derecho

 OUT1 / OUT2 de cada DRV8871 ---------------> dos terminales de su motor
```

Los motores reciben directamente los 12 V de la batería en `VM`. El XL4005
alimenta exclusivamente la electrónica de baja tensión. Esta separación evita
que la corriente de conmutación de los motores atraviese el regulador de 5 V.

## Conexión terminal a terminal

| Bloque | Terminal | Conexión |
|---|---|---|
| Batería de 12 V | Positivo | Fusible e interruptor general; desde ahí se distribuye a ambos `VM` y a `IN+` del XL4005. |
| Batería de 12 V | Negativo | Nodo de GND común. |
| XL4005 | `IN+` / `IN-` | Positivo protegido / GND común. |
| XL4005 | `OUT+` / `OUT-` | 5,0 V al pin `5V` del Mega y GND común. |
| DRV8871 izquierdo | `VM`, `GND`, `IN1`, `IN2` | 12 V, GND, D5 y D6. |
| DRV8871 derecho | `VM`, `GND`, `IN1`, `IN2` | 12 V, GND, D9 y D10. |
| Motor izquierdo | Dos cables | `OUT1` y `OUT2` del driver izquierdo. |
| Motor derecho | Dos cables | `OUT1` y `OUT2` del driver derecho. |
| Mega, Bluetooth, sensores y drivers | GND | El mismo nodo común. |

## Ajuste y seguridad

1. Antes de conectar el Mega o los módulos, ajustar `OUT+` del XL4005 a
   **5,00 V** con un multímetro. No debe superar 5,25 V.
2. No conectar la salida de 5 V del XL4005 a `VM`: ese terminal de cada
   DRV8871 recibe el positivo de batería de 12 V después del fusible.
3. Instalar cerca de cada driver un condensador electrolítico de al menos
   470 uF y tensión nominal de 25 V o superior, entre `VM` y `GND`; conservar
   también el desacoplo de 100 nF propio del módulo.
4. Si el módulo expone `nSLEEP`/`SLEEP`, fijarlo al nivel de habilitación que
   indique su serigrafía o documentación. `nFAULT` puede dejarse sin usar o
   llevarse a una entrada con resistencia de *pull-up* para diagnóstico.
5. Seleccionar fusible y sección de cable según la corriente de bloqueo de los
   motores. No es seguro fijar un valor sin conocer dicha corriente.
6. Si un motor gira en el sentido opuesto al esperado, intercambiar únicamente
   sus dos cables de salida o invertir su sentido en software; nunca intercambiar
   los polos de alimentación del driver.

## Lógica a 5 V y UART Bluetooth

La salida del XL4005 alimenta el pin `5V` del Mega, las placas HC-05/HC-06 con
regulador integrado y los tres HC-SR04. La línea `TX1` del Mega (D18, 5 V) se
reduce para el pin `RXD` del HC-05 mediante el divisor 1 kOhm / 2 kOhm:

```text
D18 (TX1) --- 1 kOhm ---+--- RXD del HC-05
                         |
                       2 kOhm
                         |
                        GND
```

El nodo queda aproximadamente a 3,3 V. `TXD` del HC-05 se conecta directamente
a D19 (`RX1`) del Mega. Todos los GND deben permanecer unidos.
