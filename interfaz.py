import cv2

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


def cajas(img, lista, activo):
    for nombre, x, y, w, h in lista:
        cv2.rectangle(img, (x, y), (x + w, y + h), NARANJA if nombre == activo else BLANCO, -1)
        texto(img, nombre, x + 15, y + 34, 0.7, BLANCO if nombre == activo else GRIS)
