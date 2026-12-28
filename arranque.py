"""Pantalla de arranque: botón o voz "link start" y luego abre el menú (main.py)."""
import json
import queue
import random
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path

APP = Path(__file__).with_name("main.py")
W, H = 800, 500

root = tk.Tk()
root.title("Link Start")
root.resizable(False, False)
canvas = tk.Canvas(root, width=W, height=H, bg="#101018", highlightthickness=0)
canvas.pack()


def animate(step=0):
    colors = ["#ff5566", "#ffaa00", "#44cc88", "#44aaff", "#aa66ff", "#ffffff"]
    for _ in range(14):
        dx, dy = random.uniform(-1, 1), random.uniform(-1, 1)
        a, b = random.randint(20, 200), random.randint(250, 550)
        canvas.create_line(W / 2 + dx * a, H / 2 + dy * a, W / 2 + dx * b, H / 2 + dy * b,
                           fill=random.choice(colors), width=random.randint(2, 6))
    if step < 35:
        root.after(30, animate, step + 1)
    else:
        root.destroy()
        subprocess.run([sys.executable, str(APP)], cwd=APP.parent)


audio = queue.Queue()
done = threading.Event()
status = canvas.create_text(W / 2, H - 60, fill="white", font=("Segoe UI", 14),
                            text="Cargando voz...")
heard = queue.Queue()


def listen():
    try:
        import sounddevice as sd
        from vosk import KaldiRecognizer, Model
        model = Model(lang="en-us")  # la primera vez descarga el modelo
        rec = KaldiRecognizer(model, 16000, json.dumps(["link start", "[unk]"]))
        with sd.RawInputStream(samplerate=16000, blocksize=4000, dtype="int16", channels=1,
                               callback=lambda data, *_: audio.put(bytes(data))):
            heard.put('Di "link start"')
            while not done.is_set():
                if rec.AcceptWaveform(audio.get()):
                    if "link start" in json.loads(rec.Result())["text"]:
                        heard.put(None)
                        return
    except Exception as error:
        heard.put(f"Voz no disponible: {error}")


def check():
    if done.is_set():
        return
    while not heard.empty():
        value = heard.get()
        if value is None:
            start()
            return
        canvas.itemconfig(status, text=value, width=W - 40)
    root.after(100, check)


def start():
    if done.is_set():
        return
    done.set()
    canvas.delete(status)
    button.destroy()
    animate()


button = tk.Button(root, text="LINK START", font=("Segoe UI", 24, "bold"), bg="#f5aa00",
                   fg="white", relief="flat", padx=30, pady=10, command=start)
canvas.create_window(W / 2, H / 2, window=button)
threading.Thread(target=listen, daemon=True).start()
check()
root.mainloop()
