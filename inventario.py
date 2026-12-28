"""Equipamiento del personaje; se guarda en equipo.json."""
import json
from pathlib import Path

OBJETOS = {"Cabeza": [None, "Casco", "Visor"],
           "Arma": [None, "Espada", "Daga"],
           "Cuerpo": [None, "Abrigo", "Armadura"]}


class Inventario:
    def __init__(self, archivo=Path(__file__).with_name("equipo.json")):
        self.archivo = Path(archivo)
        self.equipo = dict.fromkeys(OBJETOS)
        try:
            guardado = json.loads(self.archivo.read_text())
            for ranura in OBJETOS:
                if guardado.get(ranura) in OBJETOS[ranura]:
                    self.equipo[ranura] = guardado.get(ranura)
        except (OSError, ValueError, AttributeError):
            pass  # sin archivo o dañado: empieza vacío

    def cambiar(self, ranura):
        opciones = OBJETOS[ranura]
        self.equipo[ranura] = opciones[(opciones.index(self.equipo[ranura]) + 1) % len(opciones)]
        self.archivo.write_text(json.dumps(self.equipo))

    def etiquetas(self):
        """{texto del botón: ranura}"""
        return {objeto or ranura: ranura for ranura, objeto in self.equipo.items()}
