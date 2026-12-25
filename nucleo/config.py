import json
import re
from pathlib import Path
from urllib.parse import urlsplit

BASE = Path(__file__).resolve().parents[1]


def mezclar(base, cambios):
    if not isinstance(cambios, dict):
        raise ValueError
    for k, v in cambios.items():
        if k not in base or type(v) != type(base[k]):
            raise ValueError
        if k == "programas":
            if not all(isinstance(x, str) and x.strip() for x in v.values()):
                raise ValueError
            base[k] = v
        elif isinstance(v, dict):
            mezclar(base[k], v)
        elif isinstance(v, str) and not v.strip() and k != "ciudad":
            raise ValueError
        else:
            base[k] = v


def cargar(ruta=BASE / "config.json"):
    c = json.loads((BASE / "config.example.json").read_text("utf8"))
    if not ruta.exists():
        print("Falta config.json. Uso config.example.json.")
        return c
    try:
        mezclar(c, json.loads(ruta.read_text("utf-8-sig")))
        m = c["conciencia"]
        archivo = (BASE / m["archivo"]).resolve()
        if (c["modo"] not in ("local", "api") or m["max_nodos"] < 1
                or BASE / "datos" not in archivo.parents or archivo.suffix != ".json"
                or not 1 <= c["esp32"]["puerto_ws"] <= 65535
                or c["voz"]["motor"] != "windows_sapi" or abs(c["voz"]["velocidad"]) > 10
                or not re.fullmatch(r"\w+", c["api"]["api_key_env"])):
            raise ValueError
        for url in (c["local"]["ollama_url"], c["api"]["base_url"]):
            u = urlsplit(url)
            if (not u.hostname or u.username is not None or u.query or u.fragment
                    or u.scheme not in ("http", "https") or u.port == 0):
                raise ValueError
        validar_api(c["api"]["base_url"])
        from . import errores
        errores.variable = c["api"]["api_key_env"]
        return c
    except (ValueError, OSError, RecursionError):
        raise ValueError("Revisa config.json y compáralo con config.example.json.") from None


def validar_api(url):
    u = urlsplit(url)
    if u.scheme != "https" and not (u.scheme == "http" and u.hostname in ("localhost", "127.0.0.1", "::1")):
        raise ValueError("La API requiere HTTPS fuera de localhost.")
