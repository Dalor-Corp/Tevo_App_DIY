"""Un Desk a la vez. Protocolo v1 de Dalor Corp."""
import json
import socket
import time
from threading import Lock
from .asistente import Asistente


def enviar(ws, **datos):
    ws.send(json.dumps(datos, separators=(",", ":")))


def recibir(asistente, dato):
    if isinstance(dato, bytes):
        if len(dato) == 2560:
            asistente.paso(dato)
        return
    if not isinstance(dato, str) or len(dato) > 512:
        return
    try:
        m = json.loads(dato)
    except (ValueError, RecursionError):
        return
    if isinstance(m, dict):
        if m.get("tipo") == "boton":
            asistente.paso(boton=True)
        elif m.get("tipo") == "hola":
            asistente.cambiar(asistente.estado)
        elif m.get("tipo") == "fin_audio":
            return True


def reproducir(ws, pcm, asistente):
    for i in range(0, len(pcm), 3200):
        ws.send(pcm[i:i+3200])
        time.sleep(0.095)
    enviar(ws, tipo="audio_fin")
    fin = time.monotonic() + 10
    while time.monotonic() < fin:
        try:
            dato = ws.recv(timeout=1)
        except TimeoutError:
            continue
        if isinstance(dato, str) and len(dato) <= 512:
            try:
                if json.loads(dato) == {"tipo": "fin_audio"}:
                    break
            except ValueError:
                pass


def servir(c, nueva_sesion, informar):
    from websockets.sync.server import serve
    from zeroconf import ServiceInfo, Zeroconf
    from .oido import Oido
    from .voz import Voz
    puerto = c["esp32"]["puerto_ws"]
    ocupado = Lock()
    oido = Oido(c)

    def sesion(ws):
        if ws.request.path != "/ws" or not ocupado.acquire(False):
            ws.close()
            return
        try:
            oido.reiniciar()
            voz = Voz(c)

            def estado(nombre, texto):
                enviar(ws, tipo="estado", estado=nombre)
                informar(nombre, texto)

            def hablar(texto):
                reproducir(ws, voz.sintetizar(texto), asistente)

            asistente = Asistente(oido, nueva_sesion(), hablar, estado)
            while True:
                try:
                    recibir(asistente, ws.recv(timeout=0.25))
                except TimeoutError:
                    asistente.paso()
        finally:
            ocupado.release()

    tipo = "_trebordiy._tcp.local."
    with serve(sesion, "0.0.0.0", puerto, max_size=2560, compression=None) as servidor:
        red = Zeroconf()
        ips = socket.gethostbyname_ex(socket.gethostname())[2]
        # El ESP32 solo recibe la IP si el equipo tiene un nombre normal terminado en .local.
        red.register_service(ServiceInfo(tipo, "Tevo." + tipo, server="tevo-pc.local.",
                                         parsed_addresses=ips, port=puerto))
        servidor.serve_forever()
