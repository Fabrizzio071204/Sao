"""Voz en segundo plano: "system call" y luego un comando."""
import json
import queue
import threading

FRASE = "system call"


class Comandos:
    """Devuelve "menu", el destino de un comando o None."""
    def __init__(self, mapa, ventana=10):
        self.mapa, self.ventana, self.hasta = mapa, ventana, -1

    def interpretar(self, texto, t):
        llamado = FRASE in texto
        if llamado:
            self.hasta = t + self.ventana
        if t <= self.hasta:
            for frase, destino in self.mapa.items():
                if frase in texto:
                    self.hasta = -1
                    return destino
        return "menu" if llamado else None


def escuchar(frases):
    """Devuelve una cola con las frases reconocidas."""
    oidas = queue.Queue()

    def bucle():
        try:
            import sounddevice as sd
            from vosk import KaldiRecognizer, Model
            audio = queue.Queue()
            lista = [FRASE, *frases, *[f"{FRASE} {f}" for f in frases], "[unk]"]
            rec = KaldiRecognizer(Model(lang="en-us"), 16000, json.dumps(lista))
            with sd.RawInputStream(samplerate=16000, blocksize=4000, dtype="int16", channels=1,
                                   callback=lambda data, *_: audio.put(bytes(data))):
                print(f'Voz lista: di "{FRASE}"')
                while True:
                    if rec.AcceptWaveform(audio.get()):
                        oidas.put(json.loads(rec.Result())["text"])
        except Exception as error:
            print(f"Voz no disponible: {error}")

    threading.Thread(target=bucle, daemon=True).start()
    return oidas
