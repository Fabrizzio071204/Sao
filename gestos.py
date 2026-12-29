"""Lógica de gestos, sin cámara: recibe los 21 puntos (x, y) de la mano."""
import math
from collections import deque


def distancia(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def dedos(p):
    """[índice, medio, anular, meñique]: True si está estirado."""
    return [distancia(p[t], p[0]) > distancia(p[t - 2], p[0]) * 1.15 for t in (8, 12, 16, 20)]


def pose(p, alto, minimo=0.08):
    if distancia(p[0], p[9]) < alto * minimo:
        return None  # mano muy lejana
    estirados = dedos(p)
    if estirados == [True, False, False, False]:
        return "indice"
    return "palma" if all(estirados) else None


class Gestos:
    def __init__(self):
        self.rastro = deque()
        self.cuadros = self.fallos = 0
        self.palma_desde = None
        self.ultimo = -9.0
        self.factor = 1.0  # menor = más sensible

    def actualizar(self, p, alto, t, abierto):
        """Devuelve "abrir", "cerrar" o None."""
        actual = pose(p, alto) if p else None
        if actual == "palma" and abierto:
            if self.palma_desde is None:
                self.palma_desde = t
            if t - self.palma_desde > 1:
                return self._listo("cerrar", t)
        else:
            self.palma_desde = None

        if actual != "indice":
            self.fallos += 1
            if self.fallos > 3:
                self.cuadros = 0
                self.rastro.clear()
            return None
        self.fallos = 0
        self.cuadros += 1
        if self.cuadros < 3 or t - self.ultimo < 0.9:
            return None

        x, y = p[8]
        self.rastro.append((t, x, y))
        while t - self.rastro[0][0] > (0.4 if abierto else 0.8):
            self.rastro.popleft()
        if not abierto:
            if y - min(r[2] for r in self.rastro) > alto * 0.10 * self.factor:
                return self._listo("abrir", t)
        else:
            _, x0, y0 = max(self.rastro, key=lambda r: r[2])
            if y0 - y > alto * 0.22 * self.factor and abs(x - x0) < (y0 - y) * 0.6:
                return self._listo("cerrar", t)
        return None

    def _listo(self, accion, t):
        self.ultimo, self.palma_desde, self.cuadros = t, None, 0
        self.rastro.clear()
        return accion


class Seleccion:
    """Devuelve el objetivo una sola vez tras dejar el dedo encima."""
    def __init__(self, espera=1.0):
        self.espera, self.objetivo, self.desde, self.hecho = espera, None, 0, False

    def actualizar(self, objetivo, t):
        if objetivo != self.objetivo:
            self.objetivo, self.desde, self.hecho = objetivo, t, False
        elif objetivo and not self.hecho and t - self.desde >= self.espera:
            self.hecho = True
            return objetivo
        return None

    def progreso(self, t):
        if not self.objetivo or self.hecho:
            return 0
        return min((t - self.desde) / self.espera, 1)


def anclar(dedo, ancho, alto, botones=4):
    """Primer botón junto al dedo (sin taparlo) y con todo dentro de la pantalla."""
    x, y = dedo
    ax = x + 90 if x + 90 <= ancho - 280 else x - 130
    ax = max(50, min(ax, ancho - 280))
    ay = max(90, min(y - int(alto * 0.2), alto - int(alto * 0.15 * (botones - 1)) - 50))
    return ax, ay
