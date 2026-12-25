import tkinter as tk
from .cara import TINTA, PAPEL


def crear(raiz, boton):
    panel = tk.Toplevel(raiz)
    panel.overrideredirect(True)
    panel.attributes("-topmost", True)
    panel.geometry("+30+40")
    etiqueta = tk.Label(panel, bg=TINTA, fg=PAPEL, width=18, padx=18, pady=9,
                        font=("Segoe UI", 11, "bold"), cursor="hand2")
    etiqueta.pack()
    pendiente = None
    doble = False

    def inicio(e):
        nonlocal doble
        doble = False
        panel.origen = (e.x, e.y, e.x_root, e.y_root)

    def mover(e):
        nonlocal doble
        x, y, a, b = panel.origen
        if abs(e.x_root-a) + abs(e.y_root-b) > 5:
            doble = True
            panel.geometry(f"+{max(0,e.x_root-x)}+{max(0,e.y_root-y)}")

    def soltar(e):
        nonlocal pendiente
        if not doble:
            pendiente = raiz.after(400, boton)

    def abrir(e):
        nonlocal doble
        doble = True
        if pendiente:
            raiz.after_cancel(pendiente)
        raiz.deiconify()
        raiz.lift()

    etiqueta.bind("<Button-1>", inicio)
    etiqueta.bind("<B1-Motion>", mover)
    etiqueta.bind("<ButtonRelease-1>", soltar)
    etiqueta.bind("<Double-Button-1>", abrir)
    return etiqueta
