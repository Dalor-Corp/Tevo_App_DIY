from math import sin, cos, hypot
from .cara import NARANJA, TINTA, PAPEL


def dibujar(canvas, hechos, escala=1, nombre="Tevo"):
    canvas.delete("all")
    # Atracción hacia el centro y repulsión entre pares.
    puntos = [[100*cos(i*2.4), 70*sin(i*2.4)] for i in range(len(hechos))]
    for _ in range(32):
        for i, p in enumerate(puntos):
            p[0] *= .96
            p[1] *= .96
            for x, y in puntos[:i] + [[0, 0]]:
                dx, dy = p[0]-x, p[1]-y
                fuerza = max(0, 1 - hypot(dx/168, dy/56)) * .42
                p[0] += dx*fuerza
                p[1] += dy*fuerza
            p[0] = max(-220, min(220, p[0]))
            p[1] = max(-91, min(91, p[1]))
    # Reserva una franja para el nodo central y sus márgenes.
    for p in puntos:
        if abs(p[0]) < 128:
            p[0] = 128 if p[0] >= 0 else -128
        p[1] = min(74, p[1])
    for x, y in puntos:
        canvas.create_line(310, 120, 310+x, 120+y, fill="#dccbb7", width=2)
    for (x, y), dato in zip(puntos, hechos):
        canvas.create_oval(305+x, 115+y, 315+x, 125+y, fill=NARANJA, outline="")
        canvas.create_text(310+x, 139+y, text=dato[:24], fill=TINTA, width=165*escala, font=("Segoe UI", -round(13*escala)))
    canvas.create_oval(283, 93, 337, 147, fill=NARANJA, outline="")
    canvas.create_text(310, 120, text=nombre[:6], fill=PAPEL, font=("Segoe UI", -round(13*escala), "bold"))
    canvas.scale("all", 0, 0, escala, escala)
