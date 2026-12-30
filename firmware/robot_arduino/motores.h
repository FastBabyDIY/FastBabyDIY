#ifndef MOTORES_H
#define MOTORES_H

#include <Arduino.h>

// Dos DRV8871: cada driver se gobierna con IN1 e IN2.
#define MOTOR_IZQ_IN1  5
#define MOTOR_IZQ_IN2  6
#define MOTOR_DER_IN1  9
#define MOTOR_DER_IN2 10

#define VEL_MAX     230
#define VEL_NORMAL  180
#define VEL_ALERTA_AVANCE 160
#define VEL_ALERTA_GIRO   160
#define VEL_STOP      0

// Calibrado con la batería de 12 V conectada directamente a VM de ambos
// DRV8871. En las pruebas con los dos motores QL-1, PWM = 80 fue el valor
// mínimo que inició el giro en avance y en ambos sentidos de giro. No se
// aplican valores intermedios por debajo de este umbral para evitar zumbido
// sin movimiento. El límite superior de la interfaz se fija prudentemente en
// 230, aunque analogWrite() admitiría hasta 255.
#define VEL_MIN_EFECTIVA        80
#define VEL_IMPULSO_ARRANQUE   230
#define IMPULSO_ARRANQUE_MS    120UL
#define PAUSA_INVERSION_MS      20UL

typedef enum {
  MOV_ADELANTE,
  MOV_ATRAS,
  MOV_IZQUIERDA,
  MOV_DERECHA,
  MOV_STOP
} Movimiento;

void motores_init();
void motores_adelante(uint8_t velocidad);
void motores_atras(uint8_t velocidad);
void motores_izquierda(uint8_t velocidad);
void motores_derecha(uint8_t velocidad);
void motores_stop();

// permitir_impulso = false se utiliza durante ALERTA.
void motores_ejecutar(Movimiento movimiento, uint8_t velocidad,
                  bool permitir_impulso = true);

#endif
