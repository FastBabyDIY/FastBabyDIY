#ifndef BLUETOOTH_H
#define BLUETOOTH_H

#include <Arduino.h>
#include "motores.h"

// Esta revision esta destinada exclusivamente al Arduino Mega 2560.
// Serial1: RX1 = D19 (HC-05 TXD), TX1 = D18 (HC-05 RXD mediante divisor).
#if !defined(ARDUINO_AVR_MEGA2560) && !defined(ARDUINO_AVR_ADK)
  #error "Este firmware esta configurado para Arduino Mega 2560 y utiliza Serial1."
#endif

#define BT_BAUDRATE              9600UL
#define BT_CONTROL_TIMEOUT_MS    1500UL

// Tramas aceptadas, terminadas en ';' o en CR/LF:
//   C;                 prefijo de control de la aplicacion (se ignora)
//   F; B; L; R;        movimiento
//   E; o S;             parada simple, sin bloquear
//   K;                  conmutacion del bloqueo manual (STOP/REARME)
//   V:1; ... V:11;     nivel de velocidad de la aplicación
//   V:80; ... V:230;   velocidad PWM directa, para diagnóstico
// Tambien se conserva '0'...'9' y 'X' para pruebas heredadas.
typedef struct {
  Movimiento movimiento;
  uint8_t velocidad;
  bool nuevo_comando;
  // Se activa solo al recibir K;. El orquestador conmuta el bloqueo
  // enclavado y fuerza la parada, incluso si se mantienen pulsados
  // los botones fisicos.
  bool conmutar_bloqueo;
} ComandoBT;

void bluetooth_init();
bool bluetooth_disponible();
ComandoBT bluetooth_leer();
bool bluetooth_control_activo();

void bluetooth_enviar(const char* mensaje);
void bluetooth_enviar_int(int valor);
void bluetooth_enviar_milivoltios(uint16_t milivoltios);

#endif  // BLUETOOTH_H
