#include "botones.h"

static const uint8_t pines[3] = {
  BTN_ADELANTE_PIN, BTN_DERECHA_PIN, BTN_IZQUIERDA_PIN
};

static const Movimiento movimientos[3] = {
  MOV_ADELANTE, MOV_DERECHA, MOV_IZQUIERDA
};

static bool lectura_anterior[3] = { false, false, false };
static bool estado_estable[3] = { false, false, false };
static unsigned long t_cambio[3] = { 0, 0, 0 };

void botones_init() {
  const unsigned long ahora = millis();
  for (uint8_t i = 0; i < 3; ++i) {
    pinMode(pines[i], INPUT_PULLUP);
    const bool pulsado = (digitalRead(pines[i]) == LOW);
    lectura_anterior[i] = pulsado;
    estado_estable[i] = pulsado;
    t_cambio[i] = ahora;
  }
}

ComandoBtn botones_leer() {
  ComandoBtn resultado = { MOV_STOP, false };
  const unsigned long ahora = millis();

  // Prioridad local si se pulsan varios botones: adelante > derecha > izquierda.
  for (uint8_t i = 0; i < 3; ++i) {
    const bool lectura = (digitalRead(pines[i]) == LOW);

    if (lectura != lectura_anterior[i]) {
      lectura_anterior[i] = lectura;
      t_cambio[i] = ahora;
    }

    if ((unsigned long)(ahora - t_cambio[i]) >= BTN_DEBOUNCE_MS) {
      estado_estable[i] = lectura_anterior[i];
    }

    if (estado_estable[i] && !resultado.pulsado) {
      resultado.movimiento = movimientos[i];
      resultado.pulsado = true;
    }
  }

  return resultado;
}
