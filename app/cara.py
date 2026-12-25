PAPEL = "#fffaf1"
TINTA = "#392819"
NARANJA = "#ff5500"


def dibujar(lienzo, estado, escala=1, fase=0):
    from math import sin
    lienzo.delete("all")
    alto = {"reposo": 39, "escuchando": 50, "pensando": 26,
            "hablando": 22, "error": 10}[estado]
    if estado == "reposo" and fase % 54 in (51, 52):
        alto = 4
    for lado in (-1, 1):
        x = 140 + lado*43 + (14 if estado == "pensando" else 0)
        y = 48 if estado == "pensando" else 60
        for borde, color in [(1, "#ffb580"), (0, NARANJA)]:
            if estado == "hablando":
                centro = y + 4*sin(fase*.4)
                lienzo.create_line(x-20, centro+9, x, centro-30, x+20, centro+9,
                                   smooth=True, capstyle="round", width=(14+2*borde)*escala, fill=color)
            else:
                r = 16+borde
                h = alto+borde
                if h > r:
                    lienzo.create_line(x, y-h+r, x, y+h-r, capstyle="round", width=2*r*escala, fill=color)
                else:
                    lienzo.create_oval(x-r, y-h, x+r, y+h, outline="", fill=color)
    lienzo.scale("all", 0, 0, escala, escala)
