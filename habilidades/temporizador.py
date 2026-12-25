"""«Pon un temporizador de 5 minutos». Solo biblioteca estándar."""
import re
from threading import Timer

from nucleo.texto import normalizar

NUMEROS = "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis diecisiete dieciocho diecinueve veinte".split()
VALORES = {v: k for k, v in enumerate(NUMEROS)}
VALORES.update(un=1, una=1, treinta=30, cuarenta=40, cincuenta=50, sesenta=60)
PATRON = (r"(?:(?:pon(?:me)? (?:un )?)?temporizador (?:de |para )?|avisame en )"
          r"([0-9]{1,5}|" + "|".join(VALORES) + r") (segundo|minuto|hora)s?")


def puede_responder(texto):
    return bool(re.fullmatch(PATRON, normalizar(texto)))


def ejecutar(texto, contexto):
    cantidad, unidad = re.fullmatch(PATRON, normalizar(texto)).groups()
    n = int(cantidad) if cantidad.isdigit() else VALORES[cantidad]
    segundos = n * {"segundo": 1, "minuto": 60, "hora": 3600}[unidad]
    aviso = Timer(segundos, contexto["avisar"], args=["¡Terminó el temporizador!"])
    aviso.daemon = True
    aviso.start()
    return "Temporizador iniciado."
