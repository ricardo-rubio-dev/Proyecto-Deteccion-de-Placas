from tkinter import *
from PIL import Image, ImageTk
import imutils
import cv2
import numpy as np
from ultralytics import YOLO
import math
import serial
import time
import threading

# Configurar el puerto serie
arduino = serial.Serial('COM3', 9600)  # Cambia 'COM3' por el puerto correcto

time.sleep(2)  # Esperar a que la conexión se establezca

# Enviar señal al Arduino para iniciar el motor DC
arduino.write(b'I')  # Iniciar motor DC al comenzar el programa

# Variable para controlar si el escaneo debe continuar
scanning_active = True
cap = None

# Show Images
def images(img):
    img = img

    # Img detect
    img = np.array(img, dtype='uint8')
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = Image.fromarray(img)

    img_ = ImageTk.PhotoImage(image=img)
    lblimg.configure(image=img_)
    lblimg.image = img_


# Scanning Function
def Scanning():
    global lblimg, scanning_active  # Usar la variable global de control
    # Interfaz
    lblimg = Label(pantalla)
    lblimg.place(x=87, y=208)

    # Read VideoCapture
    if cap is not None and scanning_active:  # Verificar si el escaneo está activo
        ret, frame = cap.read()
        frame_show = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        if ret == True:

            results = model(frame, stream=True, verbose=False)
            for res in results:
                # Box
                boxes = res.boxes
                for box in boxes:
                    # Bounding Box
                    x1, y1, x2, y2 = box.xyxy[0]
                    x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)

                    # Error
                    if x1 < 0: x1 = 0
                    if y1 < 0: y1 = 0
                    if x2 < 0: x2 = 0
                    if y2 < 0: y2 = 0

                    # Clase
                    cls = int(box.cls[0])

                    # Confidence
                    conf = math.ceil(box.conf[0])

                    if conf > 0.5:

                        # PCB_QUEMADA
                        if cls == 0:
                            cv2.rectangle(frame_show, (x1, y1), (x2, y2), (255, 0, 0), 2)
                            text = f'{clsName[cls]} {int(conf) * 100}%'
                            cv2.putText(frame_show, text, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)
                            images(img_QUEMADA)
                            arduino.write(b'Q')  # Enviar señal a Arduino

                        # PCB_CON COMPONENTE_FALTANTE
                        if cls == 1:
                            cv2.rectangle(frame_show, (x1, y1), (x2, y2), (255, 127, 80), 2)
                            text = f'{clsName[cls]} {int(conf) * 100}%'
                            cv2.putText(frame_show, text, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 127, 80),
                                        1)
                            images(img_FALTANTES)
                            arduino.write(b'F')  # Enviar señal a Arduino

                        # PCB_BUENA
                        if cls == 2:
                            cv2.rectangle(frame_show, (x1, y1), (x2, y2), (0, 0, 255), 2)
                            text = f'{clsName[cls]} {int(conf) * 100}%'
                            cv2.putText(frame_show, text, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
                            images(img_BUENA)
                            arduino.write(b'B')  # Enviar señal a Arduino

            # Resize
            frame_show = imutils.resize(frame_show, width=640)

            # Convertir Video
            im = Image.fromarray(frame_show)
            img = ImageTk.PhotoImage(image=im)

            # Mostrar
            lblVideo.configure(image=img)
            lblVideo.image = img
            lblVideo.after(10, Scanning)

        else:
            cap.release()


# Función para detener la simulación
def detener_simulacion():
    global scanning_active, cap
    scanning_active = False
    arduino.write(b'S')  # Enviar señal al Arduino para detener el motor
    if cap is not None:
        cap.release()  # Detener la captura de video
    pantalla.quit()  # Cerrar la ventana de la interfaz gráfica
    pantalla.destroy()  # Asegurarse de destruir la ventana completamente

# main
def ventana_principal():
    global model, clsName, img_BUENA, img_QUEMADA, img_FALTANTES
    global cap, lblVideo, pantalla
    # Ventana principal
    pantalla = Tk()
    pantalla.title("CLASIFICADOR DE PCB'S")
    pantalla.geometry("1280x720")

    # Background
    imagenF = PhotoImage(file="SetUp/2.png")
    background = Label(image=imagenF)
    background.place(x=0, y=0, relwidth=1, relheight=1)

    # Model
    model = YOLO('Modelos/cuarta.pt')

    # Clases
    clsName = ['PCB_QUEMADA', 'PCB_CON COMPONENTE_FALTANTE', 'PCB_BUENA']

    # Img
    img_BUENA = cv2.imread("SetUp/BUENA.png")
    img_QUEMADA = cv2.imread("SetUp/QUEMADA.png")
    img_FALTANTES = cv2.imread("SetUp/FALTANTES.png")

    # Label Video
    lblVideo = Label(pantalla)
    lblVideo.place(x=505, y=140)

    # Cam
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    cap.set(3, 640)
    cap.set(4, 480)

    # Scanning
    Scanning()

    # Botón para detener la simulación
    btn_detener = Button(pantalla, text="Detener Simulación", command=detener_simulacion)
    btn_detener.place(x=170, y=624)

    # Loop
    pantalla.mainloop()


if __name__ == '__main__':
    ventana_principal()
