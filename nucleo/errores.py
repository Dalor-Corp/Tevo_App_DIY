import os
import sys

variable = "TEVO_API_KEY"


def registrar(error, origen="", clave=None):
    mensaje = f"{origen} {type(error).__name__}: {error}".strip()
    for valor in (clave, os.getenv(variable), os.getenv("TEVO_API_KEY")):
        if valor:
            mensaje = mensaje.replace(valor, "[oculta]")
    print(mensaje, file=sys.stderr)
