import runpy
from collections import deque
from .errores import registrar
from threading import Lock
from . import cerebro, conciencia
from .config import BASE

candado = Lock()


def cargar(carpeta=BASE / "habilidades"):
    lista = []
    for archivo in sorted(carpeta.glob("*.py")):
        try:
            h = runpy.run_path(str(archivo))
            lista.append((archivo.name, h["puede_responder"], h["ejecutar"]))
        except (Exception, SystemExit) as e:
            registrar(e, archivo.name)
    return lista


def sesion(c, lista, avisar=print):
    historial = deque(maxlen=6)

    def preguntar(texto):
        return responder(texto, c, lista, avisar, historial)
    return preguntar


def responder(texto, c, lista, avisar=print, historial=None):
    if historial is None:
        historial = deque(maxlen=6)
    m = c["conciencia"]
    with candado:
        try:
            respuesta = conciencia.responder(texto, BASE / m["archivo"], m["max_nodos"])
            hechos = conciencia.leer(BASE / m["archivo"])
        except OSError as e:
            registrar(e, "Memoria")
            return "No pude acceder a la memoria local."
    if respuesta:
        if respuesta == "Ya lo olvidé.":
            historial.clear()
        return respuesta
    for archivo, puede, ejecutar in lista:
        try:
            if puede(texto):
                respuesta = ejecutar(texto, {"config": c, "avisar": avisar})
                if isinstance(respuesta, str) and respuesta.strip():
                    historial.append((texto, respuesta))
                    return respuesta
        except (Exception, SystemExit) as e:
            registrar(e, archivo)
    respuesta = cerebro.consultar(c, texto, hechos, historial)
    historial.append((texto, respuesta))
    return respuesta
