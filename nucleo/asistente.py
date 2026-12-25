from nucleo.errores import registrar
from nucleo.oido import GRACIA
from time import monotonic


class Asistente:
    def __init__(self, oido, responder, hablar, informar):
        self.oido = oido
        self.responder = responder
        self.hablar = hablar
        self.informar = informar
        self.cambiar("reposo")

    def cambiar(self, estado, texto=""):
        self.estado = estado
        self.informar(estado, texto)

    def paso(self, bloque=None, boton=False):
        if self.estado == "error":
            if monotonic() >= self.reintentar:
                self.cambiar("reposo")
            return
        try:
            if self.estado == "reposo":
                if boton or (bloque and self.oido.activar(bloque)):
                    self.oido.reiniciar()
                    if not boton:
                        self.oido.gracia = GRACIA
                    self.cambiar("escuchando")
            elif boton or (bloque and self.oido.completo(bloque)):
                if not self.oido.hay_voz:
                    self.oido.reiniciar()
                    self.cambiar("reposo")
                    return
                self.cambiar("pensando")
                frase = self.oido.transcribir()
                if frase:
                    respuesta = self.responder(frase)
                    self.cambiar("hablando", respuesta)
                    self.hablar(respuesta)
                self.oido.reiniciar()
                self.cambiar("reposo")
        except Exception as e:
            registrar(e, __file__)
            self.reintentar = monotonic() + 2.5
            self.cambiar("error", "No pude procesar el audio. Prueba --revisar.")
