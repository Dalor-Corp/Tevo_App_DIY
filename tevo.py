from nucleo.errores import registrar
import argparse
import importlib.util
import json
import os
import sys
from queue import Queue
from threading import Event, Thread
from urllib.request import urlopen

from nucleo import audio, conciencia, enrutador, esp32
from nucleo.config import BASE, cargar
from nucleo.asistente import Asistente
from nucleo.oido import Oido
from nucleo.voz import Voz


def faltantes(c):
    paquetes = {"numpy": "numpy", "sounddevice": "sounddevice", "win32com": "pywin32",
                "faster_whisper": "faster-whisper", "openwakeword": "openwakeword",
                "onnxruntime": "onnxruntime"}
    if c["esp32"]["habilitado"]:
        paquetes.update(websockets="websockets", zeroconf="zeroconf")
    return [p for m, p in paquetes.items() if not importlib.util.find_spec(m)]


def diagnostico(c):
    print("Python", sys.version.split()[0], "· recomendado 3.11 con tkinter")
    falta = faltantes(c)
    if falta:
        print("Falta", ", ".join(falta), "· ejecuta python -m pip install -r requirements.txt")
    else:
        print("Dependencias presentes.")
    return falta


def revisar(c):
    diagnostico(c)
    try:
        import tkinter
        tkinter.Tcl()
        print("Tcl disponible.")
    except Exception as e:
        registrar(e, __file__)
        print("No se pudo cargar Tcl. Revisa Tcl/Tk en el instalador de Python y los permisos.")
    local = c["local"]
    try:
        with urlopen(local["ollama_url"].rstrip("/") + "/api/tags", timeout=3) as r:
            modelos = [m["name"] for m in json.load(r)["models"]]
        print("Ollama disponible.", local["modelo"], "instalado" if local["modelo"] in modelos else "falta")
    except Exception as e:
        registrar(e, __file__)
        print("Ollama no responde. Inícialo si usas el modo local.")
    if c["modo"] == "api":
        print("Variable de API presente." if os.getenv(c["api"]["api_key_env"]) else "Falta la variable de API.")
    try:
        with audio.microfono():
            print("Micrófono disponible.")
    except Exception as e:
        registrar(e, __file__)
        print("No pude abrir el micrófono. Revisa sounddevice y los permisos.")
    try:
        voz = Voz(c)
        print("Voz:", voz.voz.Voice.GetDescription())
        if not voz.sintetizar("Hola"):
            raise RuntimeError
        print("Audio generado en memoria.")
    except Exception as e:
        registrar(e, __file__)
        print("No se pudo sintetizar. Revisa pywin32, permisos y voces de Windows.")


def escritorio(c, lista):
    from app.ventana import abrir
    eventos = Queue()
    boton = Event()
    listo = Event()
    ruta = BASE / c["conciencia"]["archivo"]

    def informar(estado, texto=""):
        with enrutador.candado:
            hechos = conciencia.leer(ruta)
        eventos.put((estado, texto, hechos))

    def aviso(texto):
        eventos.put((None, texto, None))
        import winsound
        winsound.MessageBeep()

    sesion = enrutador.sesion(c, lista, aviso)

    def responder(texto):
        eventos.put((None, f"Te oí: «{texto}»", None))
        return sesion(texto)

    def pc():
        voz = Voz(c)
        oido = Oido(c)
        listo.set()
        with audio.microfono() as micro:
            def estado(nombre, texto):
                # Pausa el micro durante el razonamiento y la respuesta.
                if nombre == "pensando":
                    micro.stop()
                elif nombre in ("reposo", "error") and not micro.active:
                    micro.start()
                informar(nombre, texto)

            def hablar(texto):
                audio.reproducir(voz.sintetizar(texto))

            asistente = Asistente(oido, responder, hablar, estado)
            informar("reposo", "Di «Hey Jarvis» o pulsa el Notch.")
            while True:
                datos, _ = micro.read(1280)
                if boton.is_set():
                    boton.clear()
                    asistente.paso(boton=True)
                else:
                    asistente.paso(bytes(datos))

    def iniciar(funcion, nombre):
        def ejecutar():
            try:
                funcion()
            except Exception as e:
                registrar(e, __file__)
                eventos.put(("error", f"Revisa {nombre}, los modelos y las dependencias con --revisar.", None))
        Thread(target=ejecutar, daemon=True).start()

    iniciar(pc, "el audio del PC")
    if c["esp32"]["habilitado"]:
        def desk():
            listo.wait()
            esp32.servir(c, lambda: enrutador.sesion(c, lista, aviso), informar)
        iniciar(desk, "el servidor ESP32")
    abrir(eventos, boton.set, nombre=c["nombre"])


def principal():
    p = argparse.ArgumentParser(description="Tevo · Dalor DIY")
    modos = p.add_mutually_exclusive_group()
    for modo in ("texto", "demo", "revisar"):
        modos.add_argument("--" + modo, action="store_true")
    args = p.parse_args()
    if args.demo:
        from app.ventana import abrir
        abrir(Queue(), lambda: None, True, cargar()["nombre"])
        return
    c = cargar()
    if args.revisar:
        revisar(c)
    elif args.texto:
        lista = enrutador.cargar()
        preguntar = enrutador.sesion(c, lista)
        print(c["nombre"], "· escribe salir para terminar.")
        for linea in sys.stdin:
            texto = linea.strip()
            if texto.lower() == "salir":
                break
            if texto:
                print(preguntar(texto), flush=True)
    elif diagnostico(c):
        return 1
    else:
        escritorio(c, enrutador.cargar())


if __name__ == "__main__":
    try:
        sys.exit(principal())
    except KeyboardInterrupt:
        pass
    except ValueError as e:
        sys.exit(str(e))
    except Exception as e:
        registrar(e, __file__)
        sys.exit("No pude iniciar Tevo. Revisa tkinter y ejecuta python tevo.py --revisar.")
