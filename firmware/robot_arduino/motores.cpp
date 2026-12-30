#include "motores.h"

typedef enum {
  FASE_ESTABLE,
  FASE_PAUSA_INVERSION,
  FASE_IMPULSO_ARRANQUE
} FaseMotor;

static Movimiento movimiento_salida = MOV_STOP;
static uint8_t velocidad_salida = 0;
static bool salida_aplicada = false;

static Movimiento movimiento_objetivo = MOV_STOP;
static uint8_t velocidad_objetivo = 0;
static bool impulso_permitido_objetivo = true;
static FaseMotor fase_motor = FASE_ESTABLE;
static unsigned long t_fase_motor = 0;

static void aplicar_motor(uint8_t in1, uint8_t in2,
                          int8_t sentido, uint8_t velocidad) {
  if (sentido == 0 || velocidad == 0) {
    analogWrite(in1, 0);
    analogWrite(in2, 0);
    digitalWrite(in1, LOW);
    digitalWrite(in2, LOW);

  } else if (sentido > 0) {
    digitalWrite(in2, LOW);
    analogWrite(in1, velocidad);

  } else {
    digitalWrite(in1, LOW);
    analogWrite(in2, velocidad);
  }
}

static void guardar_salida(Movimiento movimiento, uint8_t velocidad) {
  movimiento_salida = movimiento;
  velocidad_salida = velocidad;
  salida_aplicada = true;
}

static void aplicar_salida(Movimiento movimiento, uint8_t velocidad) {
  switch (movimiento) {
    case MOV_ADELANTE:
      aplicar_motor(MOTOR_IZQ_IN1, MOTOR_IZQ_IN2, 1, velocidad);
      aplicar_motor(MOTOR_DER_IN1, MOTOR_DER_IN2, 1, velocidad);
      break;

    case MOV_ATRAS:
      aplicar_motor(MOTOR_IZQ_IN1, MOTOR_IZQ_IN2, -1, velocidad);
      aplicar_motor(MOTOR_DER_IN1, MOTOR_DER_IN2, -1, velocidad);
      break;

    case MOV_IZQUIERDA:
      aplicar_motor(MOTOR_IZQ_IN1, MOTOR_IZQ_IN2, -1, velocidad);
      aplicar_motor(MOTOR_DER_IN1, MOTOR_DER_IN2, 1, velocidad);
      break;

    case MOV_DERECHA:
      aplicar_motor(MOTOR_IZQ_IN1, MOTOR_IZQ_IN2, 1, velocidad);
      aplicar_motor(MOTOR_DER_IN1, MOTOR_DER_IN2, -1, velocidad);
      break;

    case MOV_STOP:
    default:
      aplicar_motor(MOTOR_IZQ_IN1, MOTOR_IZQ_IN2, 0, 0);
      aplicar_motor(MOTOR_DER_IN1, MOTOR_DER_IN2, 0, 0);
      velocidad = 0;
      movimiento = MOV_STOP;
      break;
  }

  guardar_salida(movimiento, velocidad);
}

void motores_init() {
  pinMode(MOTOR_IZQ_IN1, OUTPUT);
  pinMode(MOTOR_IZQ_IN2, OUTPUT);
  pinMode(MOTOR_DER_IN1, OUTPUT);
  pinMode(MOTOR_DER_IN2, OUTPUT);

  motores_stop();
}

void motores_adelante(uint8_t velocidad) {
  aplicar_salida(MOV_ADELANTE, velocidad);
}

void motores_atras(uint8_t velocidad) {
  aplicar_salida(MOV_ATRAS, velocidad);
}

void motores_izquierda(uint8_t velocidad) {
  aplicar_salida(MOV_IZQUIERDA, velocidad);
}

void motores_derecha(uint8_t velocidad) {
  aplicar_salida(MOV_DERECHA, velocidad);
}

void motores_stop() {
  aplicar_salida(MOV_STOP, 0);
}

void motores_ejecutar(Movimiento movimiento, uint8_t velocidad,
                      bool permitir_impulso) {
  const unsigned long ahora = millis();

  if (movimiento == MOV_STOP || velocidad == 0) {
    movimiento_objetivo = MOV_STOP;
    velocidad_objetivo = 0;
    impulso_permitido_objetivo = true;
    fase_motor = FASE_ESTABLE;

    if (!salida_aplicada || movimiento_salida != MOV_STOP) {
      aplicar_salida(MOV_STOP, 0);
    }
    return;
  }

  if (velocidad < VEL_MIN_EFECTIVA) {
    velocidad = VEL_MIN_EFECTIVA;
  }

  const bool cambio_movimiento = (movimiento != movimiento_objetivo);

  movimiento_objetivo = movimiento;
  velocidad_objetivo = velocidad;
  impulso_permitido_objetivo = permitir_impulso;

  if (cambio_movimiento) {
    if (salida_aplicada && movimiento_salida != MOV_STOP &&
        movimiento_salida != movimiento) {

      aplicar_salida(MOV_STOP, 0);
      fase_motor = FASE_PAUSA_INVERSION;
      t_fase_motor = ahora;
      return;
    }

    if (permitir_impulso) {
      aplicar_salida(movimiento,
                     max(velocidad, (uint8_t)VEL_IMPULSO_ARRANQUE));
      fase_motor = FASE_IMPULSO_ARRANQUE;
      t_fase_motor = ahora;
    } else {
      aplicar_salida(movimiento, velocidad);
      fase_motor = FASE_ESTABLE;
    }
    return;
  }

  if (fase_motor == FASE_PAUSA_INVERSION) {
    if ((unsigned long)(ahora - t_fase_motor) < PAUSA_INVERSION_MS) {
      return;
    }

    if (impulso_permitido_objetivo) {
      aplicar_salida(movimiento_objetivo,
                     max(velocidad_objetivo,
                         (uint8_t)VEL_IMPULSO_ARRANQUE));
      fase_motor = FASE_IMPULSO_ARRANQUE;
      t_fase_motor = ahora;
    } else {
      aplicar_salida(movimiento_objetivo, velocidad_objetivo);
      fase_motor = FASE_ESTABLE;
    }
    return;
  }

  if (fase_motor == FASE_IMPULSO_ARRANQUE) {
    if (!impulso_permitido_objetivo) {
      fase_motor = FASE_ESTABLE;

    } else if ((unsigned long)(ahora - t_fase_motor) <
               IMPULSO_ARRANQUE_MS) {
      return;

    } else {
      fase_motor = FASE_ESTABLE;
    }
  }

  if (!salida_aplicada ||
      movimiento_salida != movimiento_objetivo ||
      velocidad_salida != velocidad_objetivo) {

    aplicar_salida(movimiento_objetivo, velocidad_objetivo);
  }
}