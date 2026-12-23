import queue
import socket
import threading
import time
import tkinter as tk

HOST, PORT = "www.roblox.com", 443
SPIKE_MS = 150
MAX_POINTS = 60
WIDTH, HEIGHT = 600, 250

results = queue.Queue()
history = []


def measure():
    """Time a TCP connection in the background (None means it failed)."""
    while True:
        start = time.perf_counter()
        try:
            with socket.create_connection((HOST, PORT), timeout=2):
                results.put((time.perf_counter() - start) * 1000)
        except OSError:
            results.put(None)
        time.sleep(1)


def update():
    while not results.empty():
        ms = results.get()
        history.append(ms)
        del history[:-MAX_POINTS]
        if ms is None:
            status.config(text="No connection", fg="red")
        elif ms > SPIKE_MS:
            status.config(text=f"Lag spike: {ms:.0f} ms", fg="orange")
        else:
            status.config(text=f"Ping: {ms:.0f} ms", fg="green")
        draw()
    root.after(200, update)


def draw():
    canvas.delete("all")
    good = [v for v in history if v is not None]
    top = max(good + [SPIKE_MS * 1.5])

    def y_of(value):
        return HEIGHT - (value / top) * (HEIGHT - 20)

    canvas.create_line(0, y_of(SPIKE_MS), WIDTH, y_of(SPIKE_MS),
                       fill="orange", dash=(4, 4))
    step = WIDTH / (MAX_POINTS - 1)
    for i, value in enumerate(history):
        x = i * step
        if value is None:
            canvas.create_line(x, 0, x, HEIGHT, fill="red")
            continue
        if i > 0 and history[i - 1] is not None:
            canvas.create_line((i - 1) * step, y_of(history[i - 1]),
                               x, y_of(value), fill="lime", width=2)

    if good:
        stats.config(text=f"Min {min(good):.0f}  |  "
                          f"Avg {sum(good) / len(good):.0f}  |  "
                          f"Max {max(good):.0f} ms")


root = tk.Tk()
root.title("Ping Monitor")
root.resizable(False, False)

status = tk.Label(root, text="Measuring...", font=("Arial", 18, "bold"))
status.pack(pady=8)
canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="black",
                   highlightthickness=0)
canvas.pack(padx=10)
stats = tk.Label(root, text="", font=("Arial", 11))
stats.pack(pady=8)

threading.Thread(target=measure, daemon=True).start()
update()
root.mainloop()