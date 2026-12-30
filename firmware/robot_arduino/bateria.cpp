#include "bateria.h"

static EstadoBateria g_estado = { 0U, 0U, BATERIA_CRITICA };
static bool g_primera_muestra = true;
static unsigned long g_t_ultima_muestra = 0UL;

static uint16_t leer_bateria_mV() {
  uint32_t suma = 0UL;
  for (uint8_t i = 0; i < BATERIA_NUM_MUESTRAS; ++i) {
    suma += (uint16_t)analogRead(BATERIA_PIN);
  }

  const uint16_t adc = (uint16_t)((suma + (BATERIA_NUM_MUESTRAS / 2U)) /
                                  BATERIA_NUM_MUESTRAS);
  const uint32_t entrada_mV = ((uint32_t)adc * BATERIA_VREF_MV + 511UL) / 1023UL;
  uint32_t bateria_mV = (entrada_mV *
                          (BATERIA_R_SUPERIOR_OHM + BATERIA_R_INFERIOR_OHM) +
                          (BATERIA_R_INFERIOR_OHM / 2UL)) /
                         BATERIA_R_INFERIOR_OHM;
  bateria_mV = (bateria_mV * BATERIA_CALIBRACION_PERMIL + 500UL) / 1000UL;

  // Limite defensivo ante un divisor mal conectado o una lectura corrompida.
  if (bateria_mV > 20000UL) bateria_mV = 20000UL;
  return (uint16_t)bateria_mV;
}

static NivelBateria calcular_nivel(uint16_t tension_mV, NivelBateria nivel_anterior) {
  switch (nivel_anterior) {
    case BATERIA_OK:
      if (tension_mV <= BATERIA_UMBRAL_CRITICA_MV) return BATERIA_CRITICA;
      if (tension_mV <= BATERIA_UMBRAL_BAJA_MV) return BATERIA_BAJA;
      return BATERIA_OK;

    case BATERIA_BAJA:
      if (tension_mV <= BATERIA_UMBRAL_CRITICA_MV) return BATERIA_CRITICA;
      if (tension_mV >= BATERIA_UMBRAL_BAJA_MV + BATERIA_HISTERESIS_MV) {
        return BATERIA_OK;
      }
      return BATERIA_BAJA;

    case BATERIA_CRITICA:
      if (tension_mV < BATERIA_UMBRAL_CRITICA_MV + BATERIA_HISTERESIS_MV) {
        return BATERIA_CRITICA;
      }
      return (tension_mV <= BATERIA_UMBRAL_BAJA_MV) ? BATERIA_BAJA : BATERIA_OK;
  }
  return BATERIA_CRITICA;
}

// Estimacion orientativa de carga para una bateria VRLA/GEL a 25 grados C.
// Bajo demanda de los motores la tension cae, por lo que no sustituye a un
// contador de culombios ni debe emplearse como valor de capacidad exacto.
static uint8_t calcular_porcentaje(uint16_t tension_mV) {
  static const uint16_t puntos_mV[] = { 11600U, 11900U, 12050U, 12200U,
                                         12350U, 12500U, 12700U };
  static const uint8_t puntos_pct[] = {     0U,    15U,    30U,    50U,
                                            65U,    80U,   100U };
  const uint8_t num_puntos = sizeof(puntos_mV) / sizeof(puntos_mV[0]);

  if (tension_mV <= puntos_mV[0]) return puntos_pct[0];
  if (tension_mV >= puntos_mV[num_puntos - 1U]) return puntos_pct[num_puntos - 1U];

  for (uint8_t i = 1U; i < num_puntos; ++i) {
    if (tension_mV <= puntos_mV[i]) {
      const uint16_t rango_tension = puntos_mV[i] - puntos_mV[i - 1U];
      const uint8_t rango_pct = puntos_pct[i] - puntos_pct[i - 1U];
      const uint16_t posicion = tension_mV - puntos_mV[i - 1U];
      return (uint8_t)(puntos_pct[i - 1U] +
                       ((uint32_t)posicion * rango_pct + (rango_tension / 2U)) /
                       rango_tension);
    }
  }
  return 0U;
}

static void actualizar_led() {
  if (g_estado.nivel == BATERIA_OK) {
    digitalWrite(LED_BATERIA_PIN, LOW);
  } else if (g_estado.nivel == BATERIA_BAJA) {
    digitalWrite(LED_BATERIA_PIN, HIGH);
  } else {
    // Parpadeo rapido: requiere recargar cuanto antes.
    digitalWrite(LED_BATERIA_PIN, ((millis() / 250UL) & 1UL) ? HIGH : LOW);
  }
}

void bateria_init() {
  pinMode(BATERIA_PIN, INPUT);
  pinMode(LED_BATERIA_PIN, OUTPUT);
  digitalWrite(LED_BATERIA_PIN, LOW);
}

void bateria_actualizar() {
  actualizar_led();

  const unsigned long ahora = millis();
  if ((unsigned long)(ahora - g_t_ultima_muestra) < BATERIA_PERIODO_MUESTREO_MS) {
    return;
  }
  g_t_ultima_muestra = ahora;

  const uint16_t medida_mV = leer_bateria_mV();
  if (g_primera_muestra) {
    g_estado.milivoltios = medida_mV;
    g_primera_muestra = false;
  } else {
    // Filtro exponencial 7/8: elimina picos de conmutacion de los motores.
    g_estado.milivoltios = (uint16_t)(((uint32_t)g_estado.milivoltios * 7UL +
                                       medida_mV + 4UL) / 8UL);
  }
  g_estado.porcentaje = calcular_porcentaje(g_estado.milivoltios);
  g_estado.nivel = calcular_nivel(g_estado.milivoltios, g_estado.nivel);
  actualizar_led();
}

EstadoBateria bateria_estado() {
  return g_estado;
}

const char* bateria_texto_nivel(NivelBateria nivel) {
  switch (nivel) {
    case BATERIA_OK:       return "OK";
    case BATERIA_BAJA:     return "BAJA";
    case BATERIA_CRITICA:  return "CRITICA";
  }
  return "CRITICA";
}
