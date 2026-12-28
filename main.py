"""Menú por gestos. Q: salir. D: modo debug."""
import time
import urllib.request

import cv2
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision

import config as c
from gestos import Gestos, Seleccion, anclar, dedos, distancia, pose
from interfaz import barra_vida, cajas, circulos, flecha, panel, silueta, texto
from inventario import Inventario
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
    ax, ay = 0, 0
    inv = Inventario()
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
                if abierto:
                    ax, ay = anclar(p[8], ancho, alto)
            chat.recibir()

            botones = [(n, ax, ay + i * int(alto * 0.15))
                       for i, n in enumerate(c.MENU)] if abierto else []
            sub = [(n, ax + 70, ay - 26 + i * 62, 200, 52)
                   for i, n in enumerate(c.MENU[seccion])] if seccion else []
            # paneles: a la izquierda del menú si caben, si no a la derecha
            px = ax - 360 if ax >= 370 else min(ax + 290, ancho - 310)
            rapidos = [(m, px, ay - 26 + i * 62, 260, 52)
                       for i, m in enumerate(c.RAPIDOS)] if detalle == "Nuevo" else []

            ranuras = inv.etiquetas() if detalle == "Equipo" else {}
            huecos = [(n, px + 130, ay + 34 + i * 62, 160, 52) for i, n in enumerate(ranuras)]

            dedo, objetivo = (p[8] if p else None), None
            if dedo:
                for n, x, y in botones:
                    if distancia(dedo, (x, y)) <= 40:
                        objetivo = ("menu", n)
                for tipo, lista in (("sub", sub), ("enviar", rapidos), ("equipar", huecos)):
                    for caja in lista:
                        if dentro(dedo, caja):
                            objetivo = (tipo, caja[0])
            elegido = sel.actualizar(objetivo, t)
            if elegido:
                tipo, nombre = elegido
                sonar("elegir")
                if tipo == "menu":
                    seccion, detalle = nombre, "Equipo" if nombre == "Perfil" else None
                elif tipo == "equipar":
                    inv.cambiar(ranuras[nombre])
                elif tipo == "sub":
                    detalle = nombre
                else:
                    chat.enviar(nombre)
                    detalle = "Bandeja"

            capa = img.copy()
            barra_vida(capa, c.NOMBRE, c.NIVEL, c.HP)
            if botones:
                circulos(capa, botones, seccion, t - desde)
            cajas(capa, sub, detalle, insignia=True)
            if seccion:
                fila = ay + list(c.MENU).index(seccion) * int(alto * 0.15)
                if sub:
                    flecha(capa, (ax + 50, max(sub[0][2] + 14, min(fila, sub[-1][2] + 38))), -1)
            cajas(capa, rapidos, None)
            if detalle and detalle != "Nuevo":
                x, y = px, ay - 26
                lineas = list(chat.historial) if detalle == "Bandeja" else c.INFO.get(detalle, [" "])
                panel(capa, x, y, detalle)
                if seccion:
                    izquierda = x < ax
                    flecha(capa, (x + 318 if izquierda else x - 18, max(y + 20, min(fila, y + 220))),
                           1 if izquierda else -1)
                for i, linea in enumerate(lineas or ["Sin mensajes"]):
                    texto(capa, linea, x + 15, y + 90 + i * 40, 0.65, c.GRIS)
            if detalle == "Equipo":
                silueta(capa, px + 65, ay + 50, inv.equipo)
                cajas(capa, huecos, None)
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
