#include "bluetooth.h"

// No se usa SoftwareSerial: el Mega dispone de Serial1 por hardware.
static char buffer_rx[16];
static uint8_t indice_rx = 0;

static Movimiento movimiento_actual = MOV_STOP;
static uint8_t velocidad_actual = VEL_NORMAL;
static bool control_remoto = false;
static unsigned long t_ultimo_comando = 0;

static uint8_t digito_a_velocidad(char c) {
  // Compatibilidad con las pruebas heredadas '0'...'9'. Incluso el valor
  // mínimo se mantiene en el umbral experimental de giro para no solicitar
  // PWM que únicamente haría zumbar los motores.
  return (uint8_t)(VEL_MIN_EFECTIVA +
                   (((uint16_t)(c - '0') *
                     (VEL_MAX - VEL_MIN_EFECTIVA)) / 9U));
}

static void registrar_comando(ComandoBT& cmd) {
  control_remoto = true;
  t_ultimo_comando = millis();
  cmd.movimiento = movimiento_actual;
  cmd.velocidad = velocidad_actual;
  cmd.nuevo_comando = true;
}

// K; se reserva para la orden de STOP/BLOQUEO de la aplicacion. Al recibirla
// se libera tambien la prioridad Bluetooth para que, al rearmar, los botones
// fisicos vuelvan a estar disponibles de inmediato.
static void registrar_conmutacion_bloqueo(ComandoBT& cmd) {
  movimiento_actual = MOV_STOP;
  control_remoto = false;
  t_ultimo_comando = 0;
  cmd.movimiento = MOV_STOP;
  cmd.velocidad = velocidad_actual;
  cmd.nuevo_comando = true;
  cmd.conmutar_bloqueo = true;
}

// E; y S; detienen el coche, pero no deben bloquearlo: E; se usa tambien
// cuando el usuario pulsa por segunda vez una orden de direccion en la app.
static void registrar_parada_simple(ComandoBT& cmd) {
  movimiento_actual = MOV_STOP;
  control_remoto = false;
  t_ultimo_comando = 0;
  cmd.movimiento = MOV_STOP;
  cmd.velocidad = velocidad_actual;
  cmd.nuevo_comando = true;
}

static bool leer_velocidad(const char* texto, uint8_t& velocidad) {
  // Cada nivel de la aplicación representa un PWM seguro. Se conservan los
  // 11 niveles visibles de la interfaz y el nivel 6 coincide con el valor
  // nominal previamente validado (PWM 180).
  static const uint8_t PWM_POR_NIVEL[] = {
    0U, 80U, 100U, 120U, 140U, 160U,
    180U, 190U, 200U, 210U, 220U, 230U
  };

  if (*texto == '\0') return false;

  uint16_t valor = 0;
  while (*texto != '\0') {
    if (*texto < '0' || *texto > '9') return false;
    valor = (uint16_t)(valor * 10U + (uint8_t)(*texto - '0'));
    if (valor > VEL_MAX) return false;
    ++texto;
  }

  // La interfaz envía niveles 1..11. Se traducen a valores de PWM que no
  // bajan del umbral calibrado de 80. También se aceptan tramas PWM directas
  // para el Monitor Serie y para tareas de diagnóstico.
  if (valor >= 1U && valor <= 11U) {
    velocidad = PWM_POR_NIVEL[valor];
    return true;
  }

  // Una trama PWM directa inferior a 80 no ofrece par suficiente y puede
  // provocar zumbido sin movimiento en los motores.
  if (valor < VEL_MIN_EFECTIVA) return false;

  velocidad = (uint8_t)valor;
  return true;
}

static void procesar_token(ComandoBT& cmd) {
  buffer_rx[indice_rx] = '\0';
  if (indice_rx == 0) return;

  if (indice_rx == 1) {
    switch (buffer_rx[0]) {
      case 'C':  // Prefijo enviado por la aplicacion: no altera el movimiento.
        return;
      case 'F':
        movimiento_actual = MOV_ADELANTE;
        registrar_comando(cmd);
        return;
      case 'B':
        movimiento_actual = MOV_ATRAS;
        registrar_comando(cmd);
        return;
      case 'L':
        movimiento_actual = MOV_IZQUIERDA;
        registrar_comando(cmd);
        return;
      case 'R':
        movimiento_actual = MOV_DERECHA;
        registrar_comando(cmd);
        return;
      case 'S':
      case 'E':
        registrar_parada_simple(cmd);
        return;
      case 'K':
        registrar_conmutacion_bloqueo(cmd);
        return;
      case 'X':
        velocidad_actual = VEL_MAX;
        registrar_comando(cmd);
        return;
      default:
        if (buffer_rx[0] >= '0' && buffer_rx[0] <= '9') {
          velocidad_actual = digito_a_velocidad(buffer_rx[0]);
          registrar_comando(cmd);
        }
        return;
    }
  }

  if (buffer_rx[0] == 'V' && buffer_rx[1] == ':') {
    uint8_t nueva_velocidad;
    if (leer_velocidad(&buffer_rx[2], nueva_velocidad)) {
      velocidad_actual = nueva_velocidad;
      // Ajustar el selector antes de iniciar la marcha no debe activar la
      // prioridad Bluetooth ni impedir temporalmente el uso de pulsadores.
      // Si ya existe una orden remota vigente, en cambio, la nueva velocidad
      // se aplica inmediatamente y renueva su watchdog.
      if (control_remoto) {
        registrar_comando(cmd);
      } else {
        cmd.movimiento = movimiento_actual;
        cmd.velocidad = velocidad_actual;
        cmd.nuevo_comando = true;
      }
    }
  }
}

void bluetooth_init() {
  Serial1.begin(BT_BAUDRATE);
}

bool bluetooth_disponible() {
  return Serial1.available() > 0;
}

bool bluetooth_control_activo() {
  return control_remoto &&
         ((unsigned long)(millis() - t_ultimo_comando) <= BT_CONTROL_TIMEOUT_MS);
}

ComandoBT bluetooth_leer() {
  ComandoBT cmd = { movimiento_actual, velocidad_actual, false, false };

  // Al expirar la prioridad Bluetooth se evita reactivar un movimiento antiguo
  // al recibir despues una trama de velocidad aislada.
  if (control_remoto && !bluetooth_control_activo()) {
    movimiento_actual = MOV_STOP;
    control_remoto = false;
    t_ultimo_comando = 0;
    cmd.movimiento = MOV_STOP;
  }

  while (Serial1.available() > 0) {
    const char c = (char)Serial1.read();

    if (c == ';' || c == '\r' || c == '\n') {
      procesar_token(cmd);
      indice_rx = 0;
    } else if (c >= 32 && c <= 126) {
      if (indice_rx < sizeof(buffer_rx) - 1U) {
        buffer_rx[indice_rx++] = c;
      } else {
        // Trama demasiado larga o corrupta: se descarta de forma segura.
        indice_rx = 0;
      }
    } else {
      // Se descarta cualquier byte no ASCII para no propagar datos corruptos.
      indice_rx = 0;
    }
  }

  return cmd;
}

void bluetooth_enviar(const char* mensaje) {
  Serial1.print(mensaje);
}

void bluetooth_enviar_int(int valor) {
  Serial1.print(valor);
}

void bluetooth_enviar_milivoltios(uint16_t milivoltios) {
  const uint16_t enteros = milivoltios / 1000U;
  const uint16_t centesimas = (milivoltios % 1000U) / 10U;

  Serial1.print(enteros);
  Serial1.print('.');
  if (centesimas < 10U) Serial1.print('0');
  Serial1.print(centesimas);
}
