#include "ultrasonido.h"

static const uint8_t trig_pins[US_NUM_SENSORES] = {
  US_FRONTAL_TRIG, US_IZQUIERDO_TRIG, US_DERECHO_TRIG
};

static const uint8_t echo_pins[US_NUM_SENSORES] = {
  US_FRONTAL_ECHO, US_IZQUIERDO_ECHO, US_DERECHO_ECHO
};

typedef enum {
  DISPARAR,
  ESPERAR_ECO_ALTO,
  ESPERAR_ECO_BAJO,
  ESPERAR_SIGUIENTE_SENSOR
} EstadoMedicionUS;

static EstadoMedicionUS estado = DISPARAR;
static uint8_t sensor_actual = 0;
static unsigned long t_inicio_espera = 0;
static unsigned long t_inicio_eco = 0;
static unsigned long t_fin_medicion = 0;

static void guardar_lectura(LecturaUS& lectura, unsigned long duracion_us) {
  if (duracion_us == 0) {
    lectura.distancia_cm = US_DIST_MAXIMA_CM;
    lectura.en_rango = false;
    return;
  }

  const float distancia = duracion_us / 58.0f;
  lectura.distancia_cm = distancia;
  lectura.en_rango = (distancia >= US_DIST_MINIMA_CM &&
                       distancia <= US_DIST_MAXIMA_CM);
}

void ultrasonido_init() {
  for (uint8_t i = 0; i < US_NUM_SENSORES; ++i) {
    pinMode(trig_pins[i], OUTPUT);
    pinMode(echo_pins[i], INPUT);
    digitalWrite(trig_pins[i], LOW);
  }
}

bool ultrasonido_actualizar(LecturaUS lecturas[US_NUM_SENSORES]) {
  const unsigned long ahora = micros();

  switch (estado) {
    case DISPARAR:
      digitalWrite(trig_pins[sensor_actual], LOW);
      delayMicroseconds(2);
      digitalWrite(trig_pins[sensor_actual], HIGH);
      delayMicroseconds(10);
      digitalWrite(trig_pins[sensor_actual], LOW);
      t_inicio_espera = micros();
      estado = ESPERAR_ECO_ALTO;
      break;

    case ESPERAR_ECO_ALTO:
      if (digitalRead(echo_pins[sensor_actual]) == HIGH) {
        t_inicio_eco = ahora;
        estado = ESPERAR_ECO_BAJO;
      } else if ((unsigned long)(ahora - t_inicio_espera) >= US_TIMEOUT_US) {
        guardar_lectura(lecturas[sensor_actual], 0);
        t_fin_medicion = ahora;
        estado = ESPERAR_SIGUIENTE_SENSOR;
      }
      break;

    case ESPERAR_ECO_BAJO:
      if (digitalRead(echo_pins[sensor_actual]) == LOW) {
        guardar_lectura(lecturas[sensor_actual],
                        (unsigned long)(ahora - t_inicio_eco));
        t_fin_medicion = ahora;
        estado = ESPERAR_SIGUIENTE_SENSOR;
      } else if ((unsigned long)(ahora - t_inicio_eco) >= US_TIMEOUT_US) {
        guardar_lectura(lecturas[sensor_actual], 0);
        t_fin_medicion = ahora;
        estado = ESPERAR_SIGUIENTE_SENSOR;
      }
      break;

    case ESPERAR_SIGUIENTE_SENSOR:
      if ((unsigned long)(ahora - t_fin_medicion) >= US_ENTRE_SENSORES_US) {
        ++sensor_actual;
        if (sensor_actual >= US_NUM_SENSORES) {
          sensor_actual = 0;
          estado = DISPARAR;
          return true;
        }
        estado = DISPARAR;
      }
      break;
  }

  return false;
}

EstadoUS ultrasonido_evaluar_estado(const LecturaUS lecturas[US_NUM_SENSORES]) {
  EstadoUS estado_global = US_LIBRE;

  for (uint8_t i = 0; i < US_NUM_SENSORES; ++i) {
    if (!lecturas[i].en_rango) continue;

    if (lecturas[i].distancia_cm <= US_UMBRAL_PELIGRO_CM) {
      return US_PELIGRO;
    }
    if (lecturas[i].distancia_cm <= US_UMBRAL_ALERTA_CM) {
      estado_global = US_ALERTA;
    }
  }

  return estado_global;
}

bool ultrasonido_hay_peligro(const LecturaUS lecturas[US_NUM_SENSORES]) {
  return ultrasonido_evaluar_estado(lecturas) == US_PELIGRO;
}
