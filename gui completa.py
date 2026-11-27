from tkinter import *
from PIL import Image, ImageTk
import imutils
import cv2
import numpy as np
from ultralytics import YOLO
import math
import serial
import time

# Configurar el puerto serie
arduino = serial.Serial('COM3', 9600)
time.sleep(2)
arduino.write(b'I')

# Variables globales
scanning_active = True
paused = False
cap = None
last_detection_time = 0
contador_resultados = {"quemadas": 0, "faltantes": 0, "buenas": 0}

def images(img):
    global lblimg
    img = np.array(img, dtype='uint8')
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = Image.fromarray(img)
    img_ = ImageTk.PhotoImage(image=img)
    lblimg.configure(image=img_)
    lblimg.image = img_

def toggle_pause():
    global paused, scanning_active
    paused = not paused
    if paused:
        scanning_active = False
        arduino.write(b'S')  # Detener motor
        btn_pause.config(image=img_btn_play)
        btn_pause.image = img_btn_play
        btn_contador.place(x=1080, y=630)
    else:
        scanning_active = True
        arduino.write(b'I')  # Reanudar motor
        btn_pause.config(image=img_btn_pause)
        btn_pause.image = img_btn_pause
        btn_contador.place_forget()
        Scanning()

def mostrar_contador():
    total = f"""
PCB QUEMADAS: {contador_resultados['quemadas']}
FALTANTES: {contador_resultados['faltantes']}
BUENAS: {contador_resultados['buenas']}
"""
    top = Toplevel(pantalla)
    top.title("Conteo de Resultados")
    top.geometry("300x150")
    lbl = Label(top, text=total, font=("Arial", 12))
    lbl.pack(pady=20)

def Scanning():
    global lblimg, lblVideo, scanning_active, last_detection_time, cap
    if not scanning_active or cap is None:
        return

    ret, frame = cap.read()
    frame_show = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    if ret:
        results = model(frame, stream=True, verbose=False)
        current_time = time.time()
        for res in results:
            boxes = res.boxes
            for box in boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                x1, y1 = max(x1, 0), max(y1, 0)
                x2, y2 = max(x2, 0), max(y2, 0)

                cls = int(box.cls[0])
                conf = math.ceil(box.conf[0])

                if conf > 0.5:
                    if cls == 0:  # PCB_QUEMADA
                        cv2.rectangle(frame_show, (x1, y1), (x2, y2), (255, 0, 0), 2)
                        text = f'{clsName[cls]} {int(conf) * 100}%'
                        sizetext = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)[0]
                        cv2.rectangle(frame_show, (x1, y1 - sizetext[1] - 5), (x1 + sizetext[0], y1), (0, 0, 0), cv2.FILLED)
                        cv2.putText(frame_show, text, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)
                        images(img_QUEMADA)
                        if current_time - last_detection_time > 5:
                            contador_resultados["quemadas"] += 1
                            last_detection_time = current_time
                        arduino.write(b'Q')

                    elif cls == 1:  # FALTANTES
                        cv2.rectangle(frame_show, (x1, y1), (x2, y2), (255, 127, 80), 2)
                        text = f'{clsName[cls]} {int(conf) * 100}%'
                        sizetext = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)[0]
                        cv2.rectangle(frame_show, (x1, y1 - sizetext[1] - 5), (x1 + sizetext[0], y1), (0, 0, 0), cv2.FILLED)
                        cv2.putText(frame_show, text, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 127, 80), 1)
                        images(img_FALTANTES)
                        if current_time - last_detection_time > 5:
                            contador_resultados["faltantes"] += 1
                            last_detection_time = current_time
                        arduino.write(b'F')

                    elif cls == 2:  # BUENAS
                        cv2.rectangle(frame_show, (x1, y1), (x2, y2), (0, 0, 255), 2)
                        text = f'{clsName[cls]} {int(conf) * 100}%'
                        sizetext = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)[0]
                        cv2.rectangle(frame_show, (x1, y1 - sizetext[1] - 5), (x1 + sizetext[0], y1), (0, 0, 0), cv2.FILLED)
                        cv2.putText(frame_show, text, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
                        images(img_BUENA)
                        if current_time - last_detection_time > 5:
                            contador_resultados["buenas"] += 1
                            last_detection_time = current_time
                        arduino.write(b'B')

        frame_show = imutils.resize(frame_show, width=640)
        im = Image.fromarray(frame_show)
        img = ImageTk.PhotoImage(image=im)
        lblVideo.configure(image=img)
        lblVideo.image = img
        lblVideo.after(10, Scanning)
    else:
        cap.release()

def detener_simulacion():
    global scanning_active, cap
    scanning_active = False
    arduino.write(b'S')
    if cap is not None:
        cap.release()
    pantalla.quit()
    pantalla.destroy()

def ventana_principal():
    global model, clsName, img_BUENA, img_QUEMADA, img_FALTANTES
    global cap, lblVideo, pantalla, lblimg
    global img_btn_pause, img_btn_play, img_btn_contador, img_btn_detener
    global btn_pause, btn_contador

    pantalla = Tk()
    pantalla.title("CLASIFICADOR DE PCB'S")
    pantalla.attributes("-fullscreen", True)

    imagenF = PhotoImage(file="SetUp/lol.png")
    background = Label(image=imagenF)
    background.place(x=0, y=0, relwidth=1, relheight=1)

    model = YOLO('Modelos/sexta.pt')
    clsName = ['PCB_QUEMADA', 'PCB_CON COMPONENTE_FALTANTE', 'PCB_BUENA']

    img_BUENA = cv2.imread("SetUp/BUENA.png")
    img_QUEMADA = cv2.imread("SetUp/QUEMADA.png")
    img_FALTANTES = cv2.imread("SetUp/FALTANTES.png")

    lblVideo = Label(pantalla)
    lblVideo.place(x=505, y=140)

    lblimg = Label(pantalla)
    lblimg.place(x=87, y=208)

    cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)
    cap.set(3, 640)
    cap.set(4, 480)

    img_btn_pause = PhotoImage(file="SetUp/pausar.png")
    img_btn_play = PhotoImage(file="SetUp/reanudar.png")
    img_btn_contador = PhotoImage(file="SetUp/contador.png")
    img_btn_detener = PhotoImage(file="SetUp/detener.png")

    btn_pause = Button(pantalla, image=img_btn_pause, command=toggle_pause, borderwidth=0, bg="#ffffff", activebackground="#ffffff", highlightthickness=0)
    btn_pause.place(x=560, y=630)

    btn_contador = Button(pantalla, image=img_btn_contador, command=mostrar_contador, borderwidth=0, bg="#ffffff", activebackground="#ffffff", highlightthickness=0)
    btn_contador.place_forget()

    btn_detener = Button(pantalla, image=img_btn_detener, command=detener_simulacion, borderwidth=0, bg="#ffffff", activebackground="#ffffff", highlightthickness=0)
    btn_detener.place(x=170, y=624)

    Scanning()
    pantalla.mainloop()

if __name__ == '__main__':
    ventana_principal()