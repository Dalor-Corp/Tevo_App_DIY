"""PCM mono de 16 bits. Cada bloque dura 80 ms."""


def microfono():
    import sounddevice as sd
    return sd.RawInputStream(samplerate=16000, channels=1, dtype="int16", blocksize=1280)


def reproducir(datos):
    import sounddevice as sd
    with sd.RawOutputStream(samplerate=16000, channels=1, dtype="int16") as salida:
        salida.write(datos)
