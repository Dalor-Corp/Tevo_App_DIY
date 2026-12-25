"""SAPI en el mismo hilo que crea la voz. Formato del Desk DIY v1."""


class Voz:
    def __init__(self, c):
        import pythoncom
        import win32com.client
        pythoncom.CoInitialize()
        self.crear = win32com.client.Dispatch
        self.voz = self.crear("SAPI.SpVoice")
        voces = self.voz.GetVoices()
        if not voces.Count:
            raise RuntimeError("Instala una voz en Windows.")
        for i in range(voces.Count):
            voz = voces.Item(i)
            if any(x in voz.GetDescription().lower() for x in ("spanish", "español")):
                self.voz.Voice = voz
                break
        self.voz.Rate = c["voz"]["velocidad"]

    def sintetizar(self, texto):
        flujo = self.crear("SAPI.SpMemoryStream")
        formato = self.crear("SAPI.SpAudioFormat")
        formato.Type = 18
        flujo.Format = formato
        self.voz.AllowAudioOutputFormatChangesOnNextSet = False
        self.voz.AudioOutputStream = flujo
        self.voz.Speak(texto, 16)  # Texto literal, sin interpretar XML.
        return bytes(flujo.GetData())
