#ifndef BOTONES_H
#define BOTONES_H

#include <Arduino.h>
#include "motores.h"

// Conexion de cada pulsador: pin Arduino <-> pulsador <-> GND.
// Se utiliza INPUT_PULLUP: LOW representa pulsado.
#define BTN_ADELANTE_PIN   22
#define BTN_DERECHA_PIN    23
#define BTN_IZQUIERDA_PIN  24
#define BTN_DEBOUNCE_MS    40UL

typedef struct {
  Movimiento movimiento;
  bool pulsado;
} ComandoBtn;

void botones_init();
ComandoBtn botones_leer();

#endif  // BOTONES_H
