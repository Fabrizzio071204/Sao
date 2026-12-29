"""Experiencia y logros; se guardan en progreso.json."""
import json
from pathlib import Path

LOGROS = {"abrir": "Primer paso", "equipar": "Listo para pelear",
          "mensaje": "Mensajero", "voz": "System Call"}


class Progreso:
    def __init__(self, archivo=Path(__file__).with_name("progreso.json")):
        self.archivo = Path(archivo)
        try:
            self.hechos = [h for h in json.loads(self.archivo.read_text()) if h in LOGROS]
        except (OSError, ValueError, TypeError):
            self.hechos = []

    @property
    def xp(self):
        return 50 * len(self.hechos)

    @property
    def nivel(self):
        return 1 + self.xp // 100

    def lograr(self, clave):
        """Devuelve el aviso solo la primera vez."""
        if clave in self.hechos:
            return None
        self.hechos.append(clave)
        self.archivo.write_text(json.dumps(self.hechos))
        return f"Logro: {LOGROS[clave]}  +50 XP"
