"""«Abre calculadora». Solo biblioteca estándar y programas configurados."""
from nucleo.errores import registrar
import subprocess
import re
from nucleo.texto import normalizar

ORDEN = r"abre(?:me)? (?:la |el )?(.+)"


def puede_responder(texto):
    return bool(re.fullmatch(ORDEN, normalizar(texto)))


def ejecutar(texto, contexto):
    nombre = re.fullmatch(ORDEN, normalizar(texto))[1]
    ruta = next((v for k, v in contexto["config"]["programas"].items() if normalizar(k) == nombre), None)
    if not ruta or not ruta.lower().endswith(".exe"):
        return "Ese programa no está autorizado."
    try:
        subprocess.Popen([ruta], shell=False)
        return "Programa iniciado."
    except OSError as e:
        registrar(e, __file__)
        return "No pude iniciar el programa."
