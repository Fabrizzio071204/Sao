"""Efectos generados por código (Windows)."""
import math
import struct
import wave

from config import ASSETS

NOTAS = {"abrir": (660, 880, 1320), "elegir": (1040, 1560), "cerrar": (880, 520)}


def crear():
    ASSETS.mkdir(exist_ok=True)
    for nombre, notas in NOTAS.items():
        with wave.open(str(ASSETS / f"{nombre}.wav"), "wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(22050)
            for hz in notas:
                f.writeframes(b"".join(struct.pack(
                    "<h", int(7000 * (1 - i / 1600) * math.sin(2 * math.pi * hz * i / 22050)))
                    for i in range(1600)))


def sonar(nombre):
    try:
        import winsound
        winsound.PlaySound(str(ASSETS / f"{nombre}.wav"),
                           winsound.SND_FILENAME | winsound.SND_ASYNC)
    except (ImportError, RuntimeError):
        pass  # sin audio, el menú sigue funcionando
