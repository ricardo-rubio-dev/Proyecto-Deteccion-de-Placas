#include <Servo.h>

// Definir los servomotores
Servo motor1;  // Servomotor 1
Servo motor2;  // Servomotor 2

// Pines para controlar el primer motor DC (L298N)
const int IN1 = 4;
const int IN2 = 7;
const int ENA = 5;

// Pines para controlar el segundo motor DC (L298N)
const int IN3 = 6;
const int IN4 = 8;
const int ENB = 11;

// Pines para LEDs
const int LED_ROJO = 2;     // LED rojo para 'Q'
const int LED_AMARILLO = 3; // LED amarillo para 'F'
const int LED_VERDE = 12;   // LED verde para 'B'

void setup() {
  Serial.begin(9600);

  motor1.attach(9);
  motor2.attach(10);

  motor1.write(0);
  motor2.write(0);

  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(ENA, OUTPUT);

  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);
  pinMode(ENB, OUTPUT);

  analogWrite(ENA, 0);
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);

  analogWrite(ENB, 0);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);

  // Configurar pines de LEDs como salida
  pinMode(LED_ROJO, OUTPUT);
  pinMode(LED_AMARILLO, OUTPUT);
  pinMode(LED_VERDE, OUTPUT);

  // Apagar todos los LEDs al inicio
  digitalWrite(LED_ROJO, LOW);
  digitalWrite(LED_AMARILLO, LOW);
  digitalWrite(LED_VERDE, LOW);
}

void loop() {
  if (Serial.available() > 0) {
    char signal = Serial.read();

    // Apagar todos los LEDs antes de encender el correspondiente
    digitalWrite(LED_ROJO, LOW);
    digitalWrite(LED_AMARILLO, LOW);
    digitalWrite(LED_VERDE, LOW);

    if (signal == 'Q') {
      motor1.write(60);
      motor2.write(0);

      //Ambos motores DC giran al 50% de velocidad (PWM = 127)
      analogWrite(ENA, 127);
      digitalWrite(IN1, HIGH);
      digitalWrite(IN2, LOW);

      analogWrite(ENB, 127);
      digitalWrite(IN3, HIGH);
      digitalWrite(IN4, LOW);

      digitalWrite(LED_ROJO, HIGH);  // Encender LED rojo
    } 
    else if (signal == 'F') {
      motor1.write(0);
      motor2.write(60);

      analogWrite(ENA, 127);
      digitalWrite(IN1, HIGH);
      digitalWrite(IN2, LOW);

      analogWrite(ENB, 127);
      digitalWrite(IN3, HIGH);
      digitalWrite(IN4, LOW);

      digitalWrite(LED_AMARILLO, HIGH);  // Encender LED amarillo
    } 
    else if (signal == 'B') {
      motor1.write(0);
      motor2.write(0);

      analogWrite(ENA, 127);
      digitalWrite(IN1, HIGH);
      digitalWrite(IN2, LOW);

      analogWrite(ENB, 127);
      digitalWrite(IN3, HIGH);
      digitalWrite(IN4, LOW);

      digitalWrite(LED_VERDE, HIGH);  // Encender LED verde
    }
    else if (signal == 'S') {
      analogWrite(ENA, 0);
      digitalWrite(IN1, LOW);
      digitalWrite(IN2, LOW);

      analogWrite(ENB, 0);
      digitalWrite(IN3, LOW);
      digitalWrite(IN4, LOW);
    }
    else if (signal == 'I') {
      analogWrite(ENA, 127);
      digitalWrite(IN1, HIGH);
      digitalWrite(IN2, LOW);

      analogWrite(ENB, 127);
      digitalWrite(IN3, HIGH);
      digitalWrite(IN4, LOW);
    }
  }
}
