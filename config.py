from pathlib import Path

ASSETS = Path(__file__).parent / "assets"
NOMBRE, NIVEL, HP, PUERTO = "Fab", 1, 0.85, 50555
ESPERA = 1.0       # segundos encima para elegir
MANO_MIN = 0.08    # tamaño mínimo de la mano (fracción del alto)
MENU = {"Perfil": ["Estado", "Equipo", "Logros"], "Mensajes": ["Bandeja", "Nuevo"],
        "Mapa": ["Zona"], "Ajustes": ["Sonido", "Sensibilidad", "Tiempo"]}
INFO = {"Estado": ["HP 85/100", "Nivel 1"], "Logros": ["Primer gesto"],
        "Zona": ["Piso 1"], "Sonido": ["Activado"]}
RAPIDOS = ["Hola!", "Duelo?", "Voy en camino", "GG"]
NARANJA, BLANCO, GRIS = (0, 170, 245), (245, 245, 245), (90, 90, 90)
