import cv2
import numpy as np

from config import BLANCO, GRIS, NARANJA


def texto(img, valor, x, y, tam=0.8, color=BLANCO):
    cv2.putText(img, valor, (int(x), int(y)), cv2.FONT_HERSHEY_DUPLEX, tam, color, 1, cv2.LINE_AA)


def rebote(t):
    t = min(max(t, 0), 1)
    return 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2


def icono(img, nombre, x, y, color):
    if nombre == "Perfil":
        cv2.circle(img, (x, y - 9), 8, color, -1, cv2.LINE_AA)
        cv2.ellipse(img, (x, y + 18), (17, 16), 0, 180, 360, color, -1, cv2.LINE_AA)
    elif nombre == "Mensajes":
        cv2.rectangle(img, (x - 18, y - 12), (x + 18, y + 12), color, 2)
        cv2.line(img, (x - 18, y - 12), (x, y + 2), color, 2, cv2.LINE_AA)
        cv2.line(img, (x, y + 2), (x + 18, y - 12), color, 2, cv2.LINE_AA)
    elif nombre == "Mapa":
        cv2.drawMarker(img, (x, y), color, cv2.MARKER_DIAMOND, 36, 2, cv2.LINE_AA)
        cv2.circle(img, (x, y), 4, color, -1, cv2.LINE_AA)
    elif nombre == "Apps":
        for dx in (-15, 3):
            for dy in (-15, 3):
                cv2.rectangle(img, (x + dx, y + dy), (x + dx + 12, y + dy + 12), color, -1)
    else:  # Ajustes: tres deslizadores
        for dy, perilla in ((-11, 7), (0, -6), (11, 3)):
            cv2.line(img, (x - 17, y + dy), (x + 17, y + dy), color, 2, cv2.LINE_AA)
            cv2.circle(img, (x + perilla, y + dy), 5, color, -1, cv2.LINE_AA)


def circulos(img, lista, activo, transcurrido):
    """Botones que se despliegan uno por uno desde arriba."""
    arriba = lista[0][2] - 80
    for i, (nombre, x, y) in enumerate(lista):
        k = rebote((transcurrido - i * 0.13) / 0.45)
        if k <= 0.05:
            continue
        cy, r = int(arriba + (y - arriba) * k), max(int(40 * k), 2)
        cv2.circle(img, (x, cy), r, NARANJA if nombre == activo else BLANCO, -1, cv2.LINE_AA)
        cv2.circle(img, (x, cy), r + 6, BLANCO, 2, cv2.LINE_AA)
        if k > 0.7:
            icono(img, nombre, x, cy, BLANCO if nombre == activo else GRIS)


def cajas(img, lista, activo, insignia=False):
    """Filas blancas; con insignia redonda opcional."""
    for nombre, x, y, w, h in lista:
        elegido = nombre == activo
        cv2.rectangle(img, (x + 3, y + 3), (x + w + 3, y + h + 3), (150, 150, 150), -1)
        cv2.rectangle(img, (x, y), (x + w, y + h), NARANJA if elegido else BLANCO, -1)
        sangria = 14
        if insignia:
            centro = (x + 28, y + h // 2)
            cv2.circle(img, centro, 18, BLANCO if elegido else GRIS, -1, cv2.LINE_AA)
            texto(img, nombre[0], centro[0] - 8, centro[1] + 7, 0.6, NARANJA if elegido else BLANCO)
            sangria = 56
        texto(img, nombre, x + sangria, y + h // 2 + 8, 0.65, BLANCO if elegido else GRIS)


def flecha(img, punta, direccion):
    """Triángulo que une un panel con el botón activo (1: derecha, -1: izquierda)."""
    x, y = punta
    base = x - 18 * direccion
    cv2.fillConvexPoly(img, np.array([[x, y], [base, y - 14], [base, y + 14]], np.int32),
                       BLANCO, cv2.LINE_AA)


def panel(img, x, y, titulo):
    cv2.rectangle(img, (x + 4, y + 4), (x + 324, y + 364), (150, 150, 150), -1)
    cv2.rectangle(img, (x, y), (x + 320, y + 360), BLANCO, -1)
    texto(img, titulo, x + 15, y + 34, 0.8, GRIS)
    cv2.line(img, (x + 15, y + 46), (x + 305, y + 46), GRIS, 1, cv2.LINE_AA)


def barra_vida(img, nombre, nivel, hp):
    cv2.rectangle(img, (20, 24), (34, 64), BLANCO, -1)
    cv2.rectangle(img, (40, 24), (430, 64), (80, 80, 80), -1)
    texto(img, nombre, 52, 52, 0.7)
    fin = 140 + int(270 * hp)
    forma = np.array([[140, 34], [fin, 34], [fin - 12, 54], [140, 54]], np.int32)
    cv2.fillConvexPoly(img, forma, (60, 200, 120), cv2.LINE_AA)
    texto(img, f"Nv.{nivel}  {int(hp * 100)}/100", 300, 86, 0.6)


RANURAS = {  # ranura: (posición en el panel, punto del cuerpo)
    "Cabeza": ((55, 90), (160, 105)), "Cuerpo": ((45, 180), (160, 165)),
    "Manos": ((55, 270), (124, 222)), "Arma": ((265, 90), (196, 222)),
    "Escudo": ((275, 180), (182, 150)), "Pies": ((265, 270), (178, 312))}


def silueta(img, x, y, equipo):
    """Figura al centro y ranuras redondas alrededor."""
    cv2.circle(img, (x + 160, y + 102), 20, GRIS, -1, cv2.LINE_AA)
    cuerpo = [(-31, 45), (31, 45), (42, 140), (28, 143), (18, 87), (21, 147), (31, 235),
              (13, 235), (0, 160), (-13, 235), (-31, 235), (-21, 147), (-18, 87), (-28, 143),
              (-42, 140)]
    puntos = np.array([(x + 160 + i, y + 85 + j) for i, j in cuerpo], np.int32)
    cv2.fillPoly(img, [puntos], GRIS, cv2.LINE_AA)
    for ranura, ((nx, ny), (bx, by)) in RANURAS.items():
        nodo, union = (x + nx, y + ny), (x + bx, y + by)
        cv2.line(img, nodo, union, (130, 130, 130), 1, cv2.LINE_AA)
        cv2.circle(img, union, 4, BLANCO, -1, cv2.LINE_AA)
        cv2.circle(img, nodo, 19, GRIS, 2, cv2.LINE_AA)
        cv2.circle(img, nodo, 12, NARANJA if equipo[ranura] else GRIS, -1, cv2.LINE_AA)
        texto(img, equipo[ranura] or ranura, nodo[0] - 32, nodo[1] + 38, 0.45, GRIS)
