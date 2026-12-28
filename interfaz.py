import cv2

from config import BLANCO, GRIS, NARANJA


def texto(img, valor, x, y, tam=0.8, color=BLANCO):
    cv2.putText(img, valor, (int(x), int(y)), cv2.FONT_HERSHEY_DUPLEX, tam, color, 1, cv2.LINE_AA)


def rebote(t):
    t = min(max(t, 0), 1)
    return 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2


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
        texto(img, nombre[:2], x - 17, cy + 8, 0.7, BLANCO if nombre == activo else GRIS)


def cajas(img, lista, activo):
    for nombre, x, y, w, h in lista:
        cv2.rectangle(img, (x, y), (x + w, y + h), NARANJA if nombre == activo else BLANCO, -1)
        texto(img, nombre, x + 15, y + 34, 0.7, BLANCO if nombre == activo else GRIS)
