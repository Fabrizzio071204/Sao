import random
import socket
from collections import deque


class Chat:
    """Mensajes por UDP en la red local (sin cifrar)."""
    def __init__(self, nombre, puerto):
        self.nombre, self.puerto, self.id = nombre, puerto, str(random.randint(1000, 9999))
        self.historial = deque(maxlen=4)
        self.s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        self.s.bind(("", puerto))
        self.s.setblocking(False)

    def enviar(self, msg):
        self.historial.append(f"Yo: {msg}")
        try:
            self.s.sendto(f"{self.id}|{self.nombre}|{msg}".encode(), ("255.255.255.255", self.puerto))
        except OSError:
            self.historial.append("(sin conexion)")

    def recibir(self):
        try:
            origen, nombre, msg = self.s.recv(1024).decode("ascii", "replace").split("|", 2)
        except (OSError, ValueError):
            return
        if origen != self.id:
            self.historial.append(f"{nombre[:8]}: {msg[:18]}")
