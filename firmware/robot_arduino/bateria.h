#ifndef BATERIA_H
#define BATERIA_H

#include <Arduino.h>

// Entrada de medida: positivo de bateria -> 51 kOhm -> A8 -> 20 kOhm -> GND.
// A8 no coincide con los pines A0...A3 empleados por los HC-SR04.
#define BATERIA_PIN                  A8
#define LED_BATERIA_PIN              26

// El divisor 51 kOhm / 20 kOhm convierte 15 V en aproximadamente 4,23 V.
// Es seguro para la entrada analogica de 5 V del Mega incluso durante carga.
#define BATERIA_R_SUPERIOR_OHM       51000UL
#define BATERIA_R_INFERIOR_OHM       20000UL
#define BATERIA_VREF_MV              5000UL

// Ajuste fino opcional tras comparar con un multimetro. 1000 equivale a 1,000.
#define BATERIA_CALIBRACION_PERMIL   1000UL

#define BATERIA_PERIODO_MUESTREO_MS   250UL
#define BATERIA_NUM_MUESTRAS            8U

// Umbrales para una VRLA/GEL de 12 V medida sin cargador conectado.
// Se avisa antes del limite de descarga de 10,8 V (1,80 V/celda) especificado
// por el fabricante, compensando la caida de tension debida a los motores.
#define BATERIA_UMBRAL_BAJA_MV       11900U
#define BATERIA_UMBRAL_CRITICA_MV    11800U
#define BATERIA_HISTERESIS_MV         150U

typedef enum {
  BATERIA_OK,
  BATERIA_BAJA,
  BATERIA_CRITICA
} NivelBateria;

typedef struct {
  uint16_t milivoltios;
  uint8_t porcentaje;
  NivelBateria nivel;
} EstadoBateria;

void bateria_init();
void bateria_actualizar();
EstadoBateria bateria_estado();
const char* bateria_texto_nivel(NivelBateria nivel);

#endif  // BATERIA_H
