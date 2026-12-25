import json
import re
from .texto import normalizar
from pathlib import Path
from uuid import uuid4


def leer(ruta):
    if not ruta.exists():
        return []
    try:
        hechos = json.loads(ruta.read_text("utf8"))
        if isinstance(hechos, list) and all(isinstance(h, str) for h in hechos):
            return hechos
    except (ValueError, RecursionError):
        pass
    ruta.rename(ruta.with_suffix(f".dañado-{uuid4().hex}.json"))
    print("Aparté la memoria dañada en la carpeta de datos.")
    return []


def responder(texto, ruta: Path, limite):
    t = normalizar(texto)
    if re.fullmatch("qu[ée] recuerdas( de m[íi])?", t, re.I):
        return ". ".join(leer(ruta)) or "Aún no recuerdo nada."
    orden = re.fullmatch(r"(recuerda que|olvida)\s+(.+)", t, re.I)
    if not orden:
        return
    hechos = leer(ruta)
    # Conserva la escritura original del hecho, incluidas las tildes.
    palabras = list(re.finditer(r"\w+", texto))
    dato = texto[palabras[len(orden[1].split())].start():].rstrip(" .!?,")
    if orden[1].lower() == "olvida":
        clave = re.sub(r"^(lo de(l)? |que )", "", normalizar(dato)).strip()
        candidatos = [h for h in hechos if clave and clave in normalizar(h)]
        if not candidatos:
            return "No encontré ese recuerdo."
        if len(candidatos) > 1:
            return "Hay varios recuerdos. Indica uno más concreto."
        hechos.remove(candidatos[0])
        respuesta = "Ya lo olvidé."
    else:
        if len(dato) > 160:
            return "Usa un hecho de hasta 160 caracteres."
        if dato not in hechos:
            hechos.append(dato)
        respuesta = "Lo recordaré."
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_suffix(".tmp")
    tmp.write_text(json.dumps(hechos[-limite:], ensure_ascii=False), "utf8")
    tmp.replace(ruta)
    return respuesta
