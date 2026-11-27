<h1 align="center">Clasificador de PCBs con visión artificial</h1>

<p align="center">
  Inspección automática de tarjetas electrónicas con <b>YOLO</b> y una banda transportadora controlada por <b>Arduino</b>.<br>
  Python · Ultralytics YOLO · OpenCV · Tkinter · Arduino · Comunicación serial
</p>

> **🇺🇸 In English:** An automated PCB inspection station. A camera feeds a custom-trained YOLO model that classifies each board as *good*, *burnt* or *missing components*. A Tkinter app shows the live detection, and the result is sent over serial to an Arduino that drives two conveyor motors, two servo gates and status LEDs to sort the board into the right bin.

---

## Qué hace

Una estación de inspección de calidad para tarjetas electrónicas (PCBs). La placa avanza por una banda transportadora frente a una cámara. Un modelo YOLO entrenado para este proyecto la clasifica en tiempo real y un Arduino la desvía al contenedor que le corresponde.

<p align="center">
  <img src="docs/clases.png" alt="Las tres clases que detecta el modelo: PCB buena, PCB quemada y PCB con componentes faltantes" width="820">
</p>

| Clase | Qué significa | Respuesta del sistema |
|---|---|---|
| **PCB buena** | Sin defectos visibles | LED verde, las compuertas quedan abiertas y la placa sigue de largo |
| **PCB quemada** | Daño por calor o cortocircuito | LED rojo, el servo 1 la desvía |
| **Componentes faltantes** | Le faltan piezas soldadas | LED amarillo, el servo 2 la desvía |

## Cómo funciona

```mermaid
flowchart LR
  CAM["📷 Cámara<br/>OpenCV"] --> YOLO["Modelo YOLO<br/>(Ultralytics)<br/>3 clases"]
  YOLO --> GUI["Interfaz Tkinter<br/>video en vivo, recuadros,<br/>clase detectada y conteo"]
  YOLO -- "Q · F · B por serial (9600 baud)" --> ARD["Arduino"]
  GUI -- "I · S (iniciar / detener)" --> ARD
  ARD --> M["2 motores DC<br/>(puente H L298N)<br/>banda transportadora"]
  ARD --> SV["2 servomotores<br/>compuertas de desvío"]
  ARD --> LED["LEDs<br/>verde · rojo · amarillo"]
```

1. **Captura.** OpenCV lee la cámara y cada cuadro pasa por el modelo YOLO.
2. **Detección.** Para cada placa detectada se dibuja el recuadro con su clase, y en el panel de la izquierda aparece la tarjeta de la clase detectada.
3. **Acción física.** Python manda una letra por el puerto serial y el Arduino mueve los servos y prende el LED que le toca. La banda sigue avanzando.
4. **Control.** Desde la interfaz se pausa o reanuda la banda, se consulta cuántas placas hubo de cada clase y se detiene la estación.

### Protocolo serial (Python → Arduino)

| Letra | Acción |
|---|---|
| `I` | Arranca la banda (ambos motores DC al 50 % de PWM) |
| `S` | Detiene la banda |
| `B` | Placa buena: servos en reposo, LED verde |
| `Q` | Placa quemada: servo 1 a 60°, LED rojo |
| `F` | Componentes faltantes: servo 2 a 60°, LED amarillo |

## Estructura

```
PROYECTO.py                  Versión base: detección + Arduino, con botón para detener
gui completa.py              Versión completa (1280×720): pausar / reanudar, conteo de resultados
gui pantalla completa.py     Versión de demostración en 1920×1080 sin Arduino (solo visión)
proyecto ARDUINO/            Sketch del Arduino: motores DC (L298N), servos y LEDs
Modelos/                     Pesos YOLO de las 7 iteraciones de entrenamiento (primer.pt … septima.pt)
SetUp/                       Fondos de la interfaz, tarjetas de cada clase e íconos de botones
```

Cada archivo de `Modelos/` es una iteración de entrenamiento del detector; las interfaces cargan las versiones más recientes.

## Hardware

- Arduino UNO (o compatible)
- 2 motores DC con puente H **L298N** (pines 4, 5, 6, 7, 8 y 11)
- 2 servomotores (pines 9 y 10)
- 3 LEDs: rojo (pin 2), amarillo (pin 3) y verde (pin 12)
- Cámara USB

## Cómo correrlo

Requiere Python 3.10 o superior.

```bash
python -m venv venv
venv\Scripts\activate            # Windows  (source venv/bin/activate en macOS/Linux)
pip install -r requirements.txt
```

1. Carga `proyecto ARDUINO/proyecto/proyecto.ino` en el Arduino con el IDE de Arduino.
2. Revisa el puerto serial en el script (`COM3` por defecto) y cámbialo si tu Arduino usa otro.
3. Ejecuta la versión que quieras:

```bash
python "gui completa.py"              # estación completa con Arduino
python "gui pantalla completa.py"     # solo visión, sin hardware
```

## Retos técnicos

- Entrenar un detector YOLO propio para defectos que se parecen entre sí (una placa quemada y una con piezas faltantes pueden verse similares a la cámara).
- Correr la detección en tiempo real dentro de una interfaz de escritorio sin congelar el video.
- Diseñar un protocolo serial sencillo para que el software mueva hardware real: banda, compuertas y señales.
- Unir software, electrónica y mecánica en un solo sistema funcional.
