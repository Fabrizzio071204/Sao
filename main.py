"""Menú por gestos. Q: salir. D: modo debug."""
import time
import urllib.request

import cv2
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision

import config as c
from ajustes import OPCIONES, Ajustes
from apps import abrir
from gestos import Gestos, Seleccion, anclar, dedos, distancia, pose
from interfaz import RANURAS, barra_vida, cajas, circulos, flecha, panel, silueta, texto
from inventario import Inventario
from progreso import LOGROS, Progreso
from red import Chat
from sonidos import crear, sonar
from voz import Comandos, escuchar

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
    aj = Ajustes()
    prog, aviso, aviso_hasta, logro = Progreso(), "", 0, None
    oidas, voz = escuchar(c.VOZ), Comandos(c.VOZ)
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

            gestos.factor, sel.espera = aj.valor("Sensibilidad"), aj.valor("Tiempo")
            accion = gestos.actualizar(p, alto, t, abierto)
            if accion:
                abierto, seccion, detalle, desde = accion == "abrir", None, None, t
                if aj.valor("Sonido"):
                    sonar(accion)
                if abierto:
                    logro = "abrir"
                if abierto:
                    ax, ay = anclar(p[8], ancho, alto, len(c.MENU))
            orden = None if oidas.empty() else voz.interpretar(oidas.get(), t)
            if orden:
                logro, desde, detalle = "voz", t, None
                if orden in c.APPS:
                    ok = abrir(c.APPS[orden])
                    aviso, aviso_hasta = (f"Abriendo {orden}" if ok else f"No pude abrir {orden}"), t + 3
                    abierto, seccion = False, None
                else:
                    abierto, seccion = True, "Ajustes" if orden == "Ajustes" else "Apps"
                    ax, ay = anclar(p[8] if p else (ancho // 2, alto // 2), ancho, alto, len(c.MENU))
                if aj.valor("Sonido"):
                    sonar("abrir")
            chat.recibir()

            botones = [(n, ax, ay + i * int(alto * 0.15))
                       for i, n in enumerate(c.MENU)] if abierto else []
            sub = [(n, ax + 70, ay - 28 + i * 68, 270, 58)
                   for i, n in enumerate(c.MENU[seccion])] if seccion else []
            # paneles: a la izquierda del menú si caben, si no a la derecha
            px = ax - 380 if ax >= 390 else min(ax + 360, ancho - 330)
            py = max(100, ay - 60)
            rapidos = [(m, px, ay - 26 + i * 62, 260, 52)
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
            if dedo and detalle == "Equipo":
                for ranura, ((nx, ny), _) in RANURAS.items():
                    if distancia(dedo, (px + nx, py + ny)) <= 22:
                        objetivo = ("equipar", ranura)
            elegido = sel.actualizar(objetivo, t)
            if elegido:
                tipo, nombre = elegido
                if aj.valor("Sonido"):
                    sonar("elegir")
                if tipo == "menu":
                    seccion, detalle = nombre, "Equipo" if nombre == "Perfil" else None
                elif tipo == "equipar":
                    inv.cambiar(nombre)
                    logro = "equipar"
                elif tipo == "sub" and nombre in c.APPS:
                    ok = abrir(c.APPS[nombre])
                    aviso, aviso_hasta = (f"Abriendo {nombre}" if ok else f"No pude abrir {nombre}"), t + 3
                    abierto, seccion = False, None  # evita abrir otra sin querer
                elif tipo == "sub":
                    if nombre in OPCIONES and detalle == nombre:
                        aj.cambiar(nombre)
                    detalle = nombre
                else:
                    chat.enviar(nombre)
                    logro = "mensaje"
                    detalle = "Bandeja"

            capa = img.copy()
            if logro:
                nuevo = prog.lograr(logro)
                if nuevo:
                    aviso, aviso_hasta = nuevo, t + 3
                logro = None
            barra_vida(capa, c.NOMBRE, prog.nivel, c.HP)
            cv2.rectangle(capa, (40, 68), (240, 74), (80, 80, 80), -1)
            cv2.rectangle(capa, (40, 68), (40 + 2 * (prog.xp % 100), 74), c.NARANJA, -1)
            if t < aviso_hasta:
                cv2.rectangle(capa, (ancho // 2 - 240, alto - 90), (ancho // 2 + 240, alto - 35), c.BLANCO, -1)
                texto(capa, aviso, ancho // 2 - 220, alto - 54, 0.75, c.NARANJA)
            if botones:
                circulos(capa, botones, seccion, t - desde)
            cajas(capa, sub, detalle, insignia=True)
            if seccion:
                fila = ay + list(c.MENU).index(seccion) * int(alto * 0.15)
                if sub:
                    flecha(capa, (ax + 50, max(sub[0][2] + 14, min(fila, sub[-1][2] + 38))), -1)
            cajas(capa, rapidos, None)
            if detalle and detalle != "Nuevo":
                x, y = px, py
                lineas = list(chat.historial) if detalle == "Bandeja" else c.INFO.get(detalle, [" "])
                panel(capa, x, y, c.NOMBRE if detalle == "Equipo" else detalle)
                if seccion:
                    izquierda = x < ax
                    flecha(capa, (x + 338 if izquierda else x - 18, max(y + 20, min(fila, y + 340))),
                           1 if izquierda else -1)
                if detalle in OPCIONES:
                    lineas = [aj.elegido[detalle], "Elige otra vez: cambia"]
                if detalle == "Logros":
                    lineas = [LOGROS[h] for h in prog.hechos] or ["Aun no hay logros"]
                if detalle == "Estado":
                    lineas = [f"HP {int(c.HP * 100)}/100", f"Nivel {prog.nivel}", f"XP {prog.xp}"]
                for i, linea in enumerate(lineas or ["Sin mensajes"]):
                    texto(capa, linea, x + 15, y + 90 + i * 40, 0.65, c.GRIS)
            if detalle == "Equipo":
                silueta(capa, px, py, inv.equipo)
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
