"""Escucha "system call" en segundo plano (Vosk, sin internet tras la primera descarga)."""
import json
import queue
import threading

FRASE = "system call"


def escuchar():
    """Devuelve un Event que se activa cada vez que se oye la frase."""
    oido = threading.Event()

    def bucle():
        try:
            import sounddevice as sd
            from vosk import KaldiRecognizer, Model
            audio = queue.Queue()
            rec = KaldiRecognizer(Model(lang="en-us"), 16000, json.dumps([FRASE, "[unk]"]))
            with sd.RawInputStream(samplerate=16000, blocksize=4000, dtype="int16", channels=1,
                                   callback=lambda data, *_: audio.put(bytes(data))):
                print(f'Voz lista: di "{FRASE}"')
                while True:
                    if rec.AcceptWaveform(audio.get()):
                        if FRASE in json.loads(rec.Result())["text"]:
                            oido.set()
        except Exception as error:
            print(f"Voz no disponible: {error}")

    threading.Thread(target=bucle, daemon=True).start()
    return oido
