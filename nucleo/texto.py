import re
import unicodedata


def normalizar(texto):
    t = unicodedata.normalize("NFC", texto.lower())
    t = t.translate(str.maketrans("áéíóúü", "aeiouu"))
    return " ".join(re.findall(r"\w+", t))
