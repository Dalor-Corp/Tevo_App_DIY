"""«¿Qué clima hace?», «clima». Usa internet (Open-Meteo), sin paquetes extra."""
from nucleo.errores import registrar
import json
from nucleo.texto import normalizar
from urllib.parse import urlencode
from urllib.request import urlopen


def puede_responder(texto):
    return normalizar(texto).removesuffix(" hoy") in (
        "clima", "que clima hace", "como esta el clima", "dime el clima", "que tiempo hace")


def pedir(url, **datos):
    with urlopen(url + "?" + urlencode(datos), timeout=8) as r:
        return json.load(r)


def ejecutar(texto, contexto):
    ciudad = contexto["config"]["ciudad"]
    if not ciudad:
        return "Configura la ciudad en config.json para consultar el clima."
    try:
        lugar = pedir("https://geocoding-api.open-meteo.com/v1/search", name=ciudad, count=1)["results"][0]
        clima = pedir("https://api.open-meteo.com/v1/forecast", latitude=lugar["latitude"],
                      longitude=lugar["longitude"], current="temperature_2m")["current"]
        return f"En {lugar['name']} hay {clima['temperature_2m']} grados Celsius según Open-Meteo."
    except Exception as e:
        registrar(e, __file__)
        return "No pude consultar Open-Meteo. Revisa la ciudad y la conexión."
