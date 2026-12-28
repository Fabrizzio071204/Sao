"""Menú por gestos. Q: salir. D: modo debug."""
import time
import urllib.request

import cv2
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision

import config as c
from gestos import Gestos, Seleccion, dedos, distancia, pose
from interfaz import cajas, circulos, texto
from red import Chat
from sonidos import crear, sonar

URL = ("https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
       "hand_landmarker/float16/1/hand_landmarker.task")


def dentro(p, caja):
    _, x, y, w, h = caja
    return x <= p[0] <= x + w and y <= p[1] <= y + h


def main():
    modelo = c.ASSETS / "hand_landmarker.task"
    if not modelo.exists():
        c.ASSETS.mkdir(exist_ok=True)
        urllib.request.urlretrieve(URL, modelo)
    opciones = vision.HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_buffer=modelo.read_bytes()),
        running_mode=vision.RunningMode.VIDEO, num_hands=1,
        min_hand_detection_confidence=0.5, min_tracking_confidence=0.5)
    crear()
    cam = cv2.VideoCapture(0)
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    gestos, sel, chat = Gestos(), Seleccion(c.ESPERA), Chat(c.NOMBRE, c.PUERTO)
    abierto, seccion, detalle, desde, debug = False, None, None, 0, False
    inicio = time.monotonic()

    with vision.HandLandmarker.create_from_options(opciones) as detector:
        while True:
            ok, img = cam.read()
            if not ok:
                break
            img = cv2.flip(img, 1)
            alto, ancho = img.shape[:2]
            t = time.monotonic()
            foto = mp.Image(image_format=mp.ImageFormat.SRGB,
                            data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
            r = detector.detect_for_video(foto, int((t - inicio) * 1000))
            p = None
            if r.hand_landmarks:
                p = [(int(m.x * ancho), int(m.y * alto)) for m in r.hand_landmarks[0]]

            accion = gestos.actualizar(p, alto, t, abierto)
            if accion:
                abierto, seccion, detalle, desde = accion == "abrir", None, None, t
                sonar(accion)
            chat.recibir()

            bx = int(ancho * 0.55)
            botones = [(n, bx, int(alto * 0.25) + i * int(alto * 0.15))
                       for i, n in enumerate(c.MENU)] if abierto else []
            sub = [(n, bx + 70, int(alto * 0.25) + i * 62, 200, 52)
                   for i, n in enumerate(c.MENU[seccion])] if seccion else []
            rapidos = [(m, int(ancho * 0.1), int(alto * 0.25) + i * 62, 260, 52)
                       for i, m in enumerate(c.RAPIDOS)] if detalle == "Nuevo" else []

            dedo, objetivo = (p[8] if p else None), None
            if dedo:
                for n, x, y in botones:
                    if distancia(dedo, (x, y)) <= 40:
                        objetivo = ("menu", n)
                for tipo, lista in (("sub", sub), ("enviar", rapidos)):
                    for caja in lista:
                        if dentro(dedo, caja):
                            objetivo = (tipo, caja[0])
            elegido = sel.actualizar(objetivo, t)
            if elegido:
                tipo, nombre = elegido
                sonar("elegir")
                if tipo == "menu":
                    seccion, detalle = nombre, None
                elif tipo == "sub":
                    detalle = nombre
                else:
                    chat.enviar(nombre)
                    detalle = "Bandeja"

            capa = img.copy()
            texto(capa, f"{c.NOMBRE}  Nv.{c.NIVEL}  HP {int(c.HP * 100)}", 30, 50)
            if botones:
                circulos(capa, botones, seccion, t - desde)
            cajas(capa, sub, detalle)
            cajas(capa, rapidos, None)
            if detalle and detalle != "Nuevo":
                x, y = int(ancho * 0.1), int(alto * 0.25)
                lineas = list(chat.historial) if detalle == "Bandeja" else c.INFO[detalle]
                cv2.rectangle(capa, (x, y), (x + 300, y + 240), c.BLANCO, -1)
                texto(capa, detalle, x + 15, y + 40, 0.9, c.NARANJA)
                for i, linea in enumerate(lineas or ["Sin mensajes"]):
                    texto(capa, linea, x + 15, y + 90 + i * 40, 0.65, c.GRIS)
            cv2.addWeighted(capa, 0.82, img, 0.18, 0, img)

            if dedo:
                cv2.circle(img, dedo, 12, c.NARANJA, 2)
                cv2.ellipse(img, dedo, (24, 24), -90, 0, int(360 * sel.progreso(t)), c.NARANJA, 4)
            if debug and p:
                for punto in p:
                    cv2.circle(img, punto, 4, c.BLANCO, -1)
                estado = "".join("1" if d else "0" for d in dedos(p))
                texto(img, f"dedos {estado}  pose {pose(p, alto, c.MANO_MIN)}", 30, alto - 30)
            cv2.imshow("SAO gestos", img)
            tecla = cv2.waitKey(1) & 0xFF
            if tecla == ord("q"):
                break
            if tecla == ord("d"):
                debug = not debug
    cam.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
