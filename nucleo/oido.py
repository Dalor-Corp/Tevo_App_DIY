import re
from array import array
from .errores import registrar


# Bloques de 80 ms en los que aún puede sonar el final de «Hey Jarvis».
GRACIA = 6


def sin_activacion(frase):
    """«Jarvis, ¿qué hora es?» -> «¿qué hora es?». «Hey Jarvis.» -> «»."""
    return re.sub(r"^\W*(?:(?:hey|ey|hei|oye)\W+)?[jy]ar[vb]is\b[\s.,;:!]*", "", frase, flags=re.I).strip()


class Transcriptor:
    def __init__(self, fabrica, nombre):
        self.fabrica = fabrica
        self.nombre = nombre
        self.cuda = True
        try:
            self.modelo = fabrica(nombre, device="cuda", compute_type="int8_float16")
        except Exception as error:
            self.usar_cpu(error)

    def usar_cpu(self, error):
        if "cublas" in str(error).lower() or "cudnn" in str(error).lower():
            print("Whisper usará el procesador: faltan las bibliotecas CUDA 12. No es un fallo, solo tarda un poco más.")
        else:
            registrar(error, "Whisper CUDA, cambio a CPU")
        self.cuda = False
        self.modelo = self.fabrica(self.nombre, device="cpu", compute_type="int8")

    def calentar(self, audio):
        """Prueba el modelo al arrancar, para no descubrir un fallo de CUDA en la primera pregunta."""
        try:
            list(self.modelo.transcribe(audio, language="es", vad_filter=False)[0])
        except Exception as error:
            if not self.cuda:
                raise
            self.usar_cpu(error)

    def leer(self, audio):
        try:
            partes, _ = self.modelo.transcribe(audio, language="es", vad_filter=True)
            # Whisper también puede fallar al recorrer los segmentos.
            return " ".join(p.text for p in partes).strip()
        except Exception as error:
            if not self.cuda:
                raise
            self.usar_cpu(error)
            return self.leer(audio)


class Grabacion:
    ruido = 35

    def reiniciar(self):
        self.bloques = []
        self.silencio = 0
        self.hay_voz = False
        self.gracia = 0

    def aprender(self, datos):
        nivel = self.nivel(datos)
        self.ruido = .94*self.ruido + .06*min(nivel, 3*self.ruido+10)

    @staticmethod
    def nivel(datos):
        muestras = array("h", datos)
        return sum(map(abs, muestras)) / len(muestras)

    def completo(self, datos):
        # Bloques de 80 ms, tanto en el PC como en el Desk.
        self.bloques.append(datos)
        if len(self.bloques) > self.gracia and self.nivel(datos) > max(18, self.ruido*2.5):
            self.hay_voz = True
            self.silencio = 0
        else:
            self.silencio += 80
        duracion = len(self.bloques)*80
        if not self.hay_voz:
            return duracion >= 5000
        return self.silencio >= 900 or duracion >= 12000


class Oido(Grabacion):
    def __init__(self, c):
        from faster_whisper import WhisperModel
        from openwakeword.model import Model
        from openwakeword.utils import download_models
        nombre = c["wakeword"]
        download_models(model_names=[nombre])
        self.detector = Model(wakeword_models=[nombre], inference_framework="onnx")
        self.transcriptor = Transcriptor(WhisperModel, c["local"]["whisper_modelo"])
        import numpy as np
        self.transcriptor.calentar(np.zeros(16000, "float32"))
        self.reiniciar()

    def reiniciar(self):
        self.detector.reset()
        super().reiniciar()

    def activar(self, datos):
        import numpy as np
        self.aprender(datos)
        return max(self.detector.predict(np.frombuffer(datos, np.int16)).values()) > 0.5

    def transcribir(self):
        import numpy as np
        audio = np.frombuffer(b"".join(self.bloques), np.int16).astype("float32") / 32768
        return sin_activacion(self.transcriptor.leer(audio))
