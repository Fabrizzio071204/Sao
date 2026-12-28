"""Ajustes del usuario; se guardan en ajustes.json."""
import json
from pathlib import Path

# nombre: {texto: valor}; la primera opción es la de fábrica
OPCIONES = {"Sonido": {"Activado": True, "Apagado": False},
            "Sensibilidad": {"Normal": 1.0, "Alta": 0.7, "Baja": 1.3},
            "Tiempo": {"1 s": 1.0, "1.5 s": 1.5, "0.6 s": 0.6}}


class Ajustes:
    def __init__(self, archivo=Path(__file__).with_name("ajustes.json")):
        self.archivo = Path(archivo)
        self.elegido = {n: next(iter(o)) for n, o in OPCIONES.items()}
        try:
            guardado = json.loads(self.archivo.read_text())
            for n, o in OPCIONES.items():
                if guardado.get(n) in o:
                    self.elegido[n] = guardado[n]
        except (OSError, ValueError, AttributeError):
            pass

    def valor(self, nombre):
        return OPCIONES[nombre][self.elegido[nombre]]

    def cambiar(self, nombre):
        textos = list(OPCIONES[nombre])
        self.elegido[nombre] = textos[(textos.index(self.elegido[nombre]) + 1) % len(textos)]
        self.archivo.write_text(json.dumps(self.elegido))
