#include "motores.h"
#include "bluetooth.h"
#include "ultrasonido.h"
#include "botones.h"
#include "bateria.h"

#define PERIODO_DEBUG_MS 500UL
#define PERIODO_BATERIA_BT_MS 1000UL
#define RONDAS_SIN_PELIGRO_REARME 3U

static LecturaUS g_lecturas[US_NUM_SENSORES];
static EstadoUS g_estado_us = US_PELIGRO;  // Fail-safe hasta completar la primera ronda.
static bool g_ultrasonidos_listos = false;
static bool g_bloqueo_peligro = false;
static uint8_t g_rondas_sin_peligro = 0;
static ComandoBT g_comando_bt = { MOV_STOP, VEL_NORMAL, false, false };
// Bloqueo enclavado desde la app: impide cualquier movimiento, tanto por
// Bluetooth como por pulsadores, hasta recibir de nuevo K;.
static bool g_bloqueo_manual = false;
static unsigned long t_debug = 0;
static unsigned long t_bateria_bt = 0;

static ComandoBT seleccionar_comando() {
  // Se leen aun bloqueados para mantener actualizado el antirrebote. No
  // obstante, su resultado se ignora mientras el bloqueo manual este activo.
  const ComandoBtn comando_btn = botones_leer();

  if (g_bloqueo_manual) {
    ComandoBT cmd = { MOV_STOP, g_comando_bt.velocidad, false, false };
    return cmd;
  }

  // Bluetooth tiene prioridad mientras su ultimo comando siga vigente.
  if (bluetooth_control_activo()) {
    return g_comando_bt;
  }

  if (comando_btn.pulsado) {
    ComandoBT cmd = { comando_btn.movimiento, g_comando_bt.velocidad, true, false };
    return cmd;
  }

  ComandoBT cmd = { MOV_STOP, g_comando_bt.velocidad, false, false };
  return cmd;
}
static void aplicar_movimiento_seguro(const ComandoBT& comando) {
  // Defensa adicional: aunque una orden llegase en la misma iteracion, el
  // bloqueo manual siempre ordena detener los dos motores.
  if (g_bloqueo_manual) {
    motores_ejecutar(MOV_STOP, 0);
    return;
  }

  if (!g_ultrasonidos_listos) {
    motores_ejecutar(MOV_STOP, 0);
    return;
  }

  Movimiento movimiento = comando.movimiento;
  uint8_t velocidad = comando.velocidad;
  // PELIGRO inmoviliza el vehiculo independientemente de la orden recibida.
  // El bloqueo se enclava para que una lectura perdida del HC-SR04 no permita
  // reanudar un giro mientras el obstaculo sigue cerca.
  if (g_bloqueo_peligro && movimiento != MOV_STOP) {
    motores_ejecutar(MOV_STOP, 0);
    return;
  }
  // En ALERTA se mantiene el control, pero la velocidad nunca puede aumentar:
  // se conserva la seleccionada si es menor o igual que 160 y se limita a
  // 160 si era superior. El impulso de arranque se desactiva expresamente
  // para que un cambio de sentido dentro de la zona de alerta no llegue a
  // PWM 230.
  if (g_estado_us == US_ALERTA && movimiento != MOV_STOP) {
    const uint8_t limite_alerta =
      (movimiento == MOV_ADELANTE) ? VEL_ALERTA_AVANCE : VEL_ALERTA_GIRO;
    const uint8_t velocidad_alerta = min(velocidad, limite_alerta);
    motores_ejecutar(movimiento, velocidad_alerta, false);
    return;
  }
  motores_ejecutar(movimiento, velocidad);
}
static void enviar_telemetria() {
  const EstadoBateria bateria = bateria_estado();
  Serial.print(F("US F:"));
  Serial.print(g_lecturas[US_FRONTAL].distancia_cm, 1);
  Serial.print(F("cm I:"));
  Serial.print(g_lecturas[US_IZQUIERDO].distancia_cm, 1);
  Serial.print(F("cm D:"));
  Serial.print(g_lecturas[US_DERECHO].distancia_cm, 1);
  Serial.print(F("cm | Estado:"));
  switch (g_estado_us) {
    case US_LIBRE:   Serial.println(F("LIBRE"));   break;
    case US_ALERTA:  Serial.println(F("ALERTA"));  break;
    case US_PELIGRO: Serial.println(F("PELIGRO")); break;
  }
  Serial.print(F("Bloqueo de peligro: "));
  Serial.println(g_bloqueo_peligro ? F("ACTIVO") : F("LIBRE"));
  Serial.print(F("Bloqueo manual: "));
  Serial.println(g_bloqueo_manual ? F("ACTIVO") : F("LIBRE"));
  Serial.print(F("Bateria: "));
  Serial.print(bateria.milivoltios / 1000U);
  Serial.print('.');
  if (((bateria.milivoltios % 1000U) / 10U) < 10U) Serial.print('0');
  Serial.print((bateria.milivoltios % 1000U) / 10U);
  Serial.print(F(" V ("));
  Serial.print(bateria.porcentaje);
  Serial.print(F(" %) - "));
  Serial.println(bateria_texto_nivel(bateria.nivel));

}

static void enviar_telemetria_bateria() {
  const EstadoBateria bateria = bateria_estado();
  // Linea directamente legible por MIT App Inventor. Al usar un unico tipo
  // de telemetria en Bluetooth no se mezclan las medidas de ultrasonidos con
  // el indicador de bateria de la pantalla.
  if (bateria.nivel == BATERIA_BAJA) {
    bluetooth_enviar("BATERIA BAJA - RECARGAR: ");
  } else if (bateria.nivel == BATERIA_CRITICA) {
    bluetooth_enviar("BATERIA CRITICA - DETENER Y RECARGAR: ");
  } else {
    bluetooth_enviar("Bateria: ");
  }
  bluetooth_enviar_milivoltios(bateria.milivoltios);
  bluetooth_enviar(" V\n");
}

void setup() {
  Serial.begin(115200);
  Serial.println(F("=== Fast Baby - Mega 2560 ==="));
  motores_init();
  botones_init();
  bluetooth_init();
  ultrasonido_init();
  bateria_init();
  Serial.println(F("Modulos inicializados. Esperando comandos Bluetooth."));
}
void loop() {
  // Lectura filtrada de bateria. Su duracion es inferior a 1 ms cada 250 ms,
  // por lo que no compromete la recepcion Bluetooth ni el control de motores.
  bateria_actualizar();

  // Servicio no bloqueante de ultrasonidos: nunca usa pulseIn().
  if (ultrasonido_actualizar(g_lecturas)) {
    g_estado_us = ultrasonido_evaluar_estado(g_lecturas);
    g_ultrasonidos_listos = true;
    if (g_estado_us == US_PELIGRO) {
      g_bloqueo_peligro = true;
      g_rondas_sin_peligro = 0;
    } else if (g_bloqueo_peligro) {
      ++g_rondas_sin_peligro;
      if (g_rondas_sin_peligro >= RONDAS_SIN_PELIGRO_REARME) {
        g_bloqueo_peligro = false;
        g_rondas_sin_peligro = 0;
      }
    }
  }
  // Se vacia todo el buffer de Serial1 en cada iteracion.
  const ComandoBT cmd_recibido = bluetooth_leer();
  if (cmd_recibido.nuevo_comando) {
    g_comando_bt = cmd_recibido;
  }
  if (cmd_recibido.conmutar_bloqueo) {
    g_bloqueo_manual = !g_bloqueo_manual;
    // K; nunca deja una orden de movimiento pendiente al bloquear o rearmar.
    g_comando_bt.movimiento = MOV_STOP;
    Serial.print(F("Bloqueo manual: "));
    Serial.println(g_bloqueo_manual ? F("ACTIVADO") : F("DESACTIVADO"));
    // El estado se conserva en la telemetria USB. No se envia esta trama por
    // Bluetooth para no sustituir en la app la linea periodica de bateria.
  }
  const ComandoBT comando = seleccionar_comando();
  aplicar_movimiento_seguro(comando);
  const unsigned long ahora = millis();
  if ((unsigned long)(ahora - t_debug) >= PERIODO_DEBUG_MS) {
    t_debug = ahora;
    enviar_telemetria();
  }
  if ((unsigned long)(ahora - t_bateria_bt) >= PERIODO_BATERIA_BT_MS) {
    t_bateria_bt = ahora;
    enviar_telemetria_bateria();
  }
}
