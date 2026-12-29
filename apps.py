"""Abre enlaces y programas desde el menú."""
import os
import shutil
import webbrowser


def abrir(destino):
    """True si se pudo pedir la apertura."""
    try:
        if destino.startswith("http"):
            return webbrowser.open(destino)
        os.startfile(shutil.which(destino) or destino)
        return True
    except (OSError, AttributeError):
        return False
