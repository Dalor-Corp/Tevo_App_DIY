"""Habilidad de ejemplo para Tevo App DIY.

Frases que la activan: «qué hora es», «dime la hora», «qué fecha es hoy».
Dependencias extra: ninguna (solo librería estándar de Python).
"""
import re
from nucleo.texto import normalizar
from datetime import datetime


def puede_responder(texto: str) -> bool:
    t = normalizar(texto)
    return bool(re.fullmatch(
        r"(?:(?:dime|me dices|me puedes decir) )?"
        r"(?:que (?:horas?|fecha|dia) (?:es|son|tienes)|la hora|la fecha|hora actual|a cuanto estamos|a que fecha estamos)"
        r"(?: ahora| hoy)?(?: por favor)?", t))


def ejecutar(texto: str, contexto: dict | None = None) -> str:
    ahora = datetime.now()
    t = normalizar(texto)
    if not re.search(r"\bhoras?\b", t):
        return ahora.strftime("Hoy es %d/%m/%Y.")
    return ahora.strftime("Son las %H:%M.")
