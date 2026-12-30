#ifndef ULTRASONIDO_H
#define ULTRASONIDO_H

#include <Arduino.h>

// HC-SR04 frontal e izquierdo: pines analogicos usados como digitales.
#define US_FRONTAL_TRIG     A0
#define US_FRONTAL_ECHO     A1
#define US_IZQUIERDO_TRIG   A2
#define US_IZQUIERDO_ECHO   A3

// El tercer sensor no comparte pines con los motores ni con Serial1.
#define US_DERECHO_TRIG      7
#define US_DERECHO_ECHO      8

#define US_DIST_MINIMA_CM      2
#define US_DIST_MAXIMA_CM    400
#define US_UMBRAL_PELIGRO_CM  15
#define US_UMBRAL_ALERTA_CM   30

#define US_TIMEOUT_US          25000UL
#define US_ENTRE_SENSORES_US    3000UL

#define US_FRONTAL      0
#define US_IZQUIERDO    1
#define US_DERECHO      2
#define US_NUM_SENSORES 3

typedef struct {
  float distancia_cm;
  bool en_rango;
} LecturaUS;

typedef enum {
  US_LIBRE,
  US_ALERTA,
  US_PELIGRO
} EstadoUS;

void ultrasonido_init();

// Servicio no bloqueante. Debe llamarse en todas las iteraciones del loop.
// Devuelve true al completar una ronda de los tres sensores.
bool ultrasonido_actualizar(LecturaUS lecturas[US_NUM_SENSORES]);

EstadoUS ultrasonido_evaluar_estado(const LecturaUS lecturas[US_NUM_SENSORES]);
bool ultrasonido_hay_peligro(const LecturaUS lecturas[US_NUM_SENSORES]);

#endif  // ULTRASONIDO_H
