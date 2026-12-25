import tkinter as tk
from time import monotonic
from . import cara, grafo, notch


def espera(segundos):
    """Título y aviso mientras piensa, para que una respuesta lenta no parezca un bloqueo."""
    titulo = "Pensando" + (f" · {int(segundos)} s" if segundos >= 5 else "")
    aviso = "El modelo está tardando. Puede estar cargando u ocupado con otra aplicación." if segundos >= 20 else ""
    return titulo, aviso


def abrir(eventos, boton, demo=False, nombre="Tevo"):
    import sys
    if sys.platform == "win32":
        import ctypes
        usuario = ctypes.windll.user32
        try:
            usuario.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
        except AttributeError:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
    raiz = tk.Tk()
    raiz.title(nombre + "  ·  Dalor DIY")
    escala = raiz.winfo_fpixels("1i") / 96
    if sys.platform == "win32" and hasattr(usuario, "GetDpiForWindow"):
        escala = (usuario.GetDpiForWindow(raiz.winfo_id()) or 96) / 96
    raiz.tk.call("tk", "scaling", escala*96/72)
    raiz.configure(bg=cara.PAPEL)
    raiz.resizable(False, False)

    def rotulo(tamano, texto="", **opciones):
        r = tk.Label(raiz, bg=cara.PAPEL, fg=cara.TINTA, text=texto,
                     font=("Segoe UI", tamano, "bold"), **opciones)
        r.pack(pady=6)
        return r

    rotulo(11, nombre.upper() + ("    /    DEMO" if demo else "    /    DALOR DIY"))
    ojos = tk.Canvas(raiz, width=round(280*escala), height=round(120*escala), bg=cara.PAPEL, highlightthickness=0)
    ojos.pack()
    titulo = rotulo(21)
    frase = rotulo(12, wraplength=round(570*escala), height=3)
    rotulo(10, nombre.upper() + " CONCIENCIA")
    mapa = tk.Canvas(raiz, width=round(620*escala), height=round(240*escala), bg=cara.PAPEL, highlightthickness=0)
    mapa.pack(padx=18)
    rotulo(9, "Notch    ·    Un clic para escuchar o parar    ·    Doble clic para volver")
    flotante = notch.crear(raiz, boton)

    actual = "reposo"
    desde = monotonic()
    dicho = ""

    def animar(fase=0):
        cara.dibujar(ojos, actual, escala, fase)
        raiz.after(70, animar, fase+1)

    def mostrar(estado, texto, hechos):
        nonlocal actual, desde, dicho
        if estado is None:
            dicho = texto[:175]
            frase.config(text=dicho)
            return
        if estado == "pensando":
            desde = monotonic()
            dicho = ""
        actual = estado
        titulo.config(text=estado.capitalize())
        flotante.config(text="••   " + estado.capitalize())
        if texto:
            frase.config(text=texto[:175])
        if hechos is not None:
            grafo.dibujar(mapa, hechos, escala, nombre)

    def actualizar():
        while not eventos.empty():
            mostrar(*eventos.get())
        if actual == "pensando":
            nombre_estado, aviso = espera(monotonic() - desde)
            titulo.config(text=nombre_estado)
            if aviso:
                frase.config(text=(dicho + "\n" + aviso).strip())
        raiz.after(75, actualizar)

    def ejemplo(i=0):
        estados = ["reposo", "escuchando", "pensando", "hablando", "error"]
        textos = ["Di «Hey Jarvis»", "Recuerda que me gusta el café", "…",
                  "Lo recordaré.", "Ejemplo de error de audio"]
        mostrar(estados[i], textos[i], ["Me gusta el café", "Estudio robótica", "Toco guitarra"])
        raiz.after(2000, ejemplo, (i+1) % 5)

    if demo:
        ejemplo()
    else:
        mostrar("reposo", "Preparando voz y modelos…", [])
        actualizar()
    animar()
    raiz.mainloop()
