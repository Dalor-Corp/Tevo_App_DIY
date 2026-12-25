import io
import json
import os
import tempfile
import unittest
from array import array
from contextlib import redirect_stderr
from pathlib import Path
from unittest.mock import Mock, patch
from uuid import uuid4

from app import cara, grafo
from habilidades import abrir_programa, clima, ejemplo_hora, temporizador
from nucleo import config, enrutador
from nucleo.asistente import Asistente
from nucleo.oido import GRACIA, sin_activacion, Grabacion, Transcriptor


class Revision(unittest.TestCase):
    def test_frases(self):
        casos = [
            (ejemplo_hora, ["¿Qué hora es ahora?", "Dime, qué hora es.", "¿Me dices la hora?",
                            "qué día es hoy", "a cuánto estamos", "Dime la fecha"],
             ["ahora", "una hora de clase", "a qué hora es la reunión"]),
            (clima, ["¿Qué clima hace hoy?", "¿Cómo está el clima?"], ["el clima de trabajo"]),
            (temporizador, ["Ponme un temporizador de cinco minutos.", "Avísame en 10 minutos"],
             ["avísame en casa", "cinco minutos"]),
            (abrir_programa, ["¡Ábreme la calculadora!"], ["no abras la calculadora"])]
        for habilidad, positivas, negativas in casos:
            for texto in positivas + negativas:
                self.assertEqual(habilidad.puede_responder(texto), texto in positivas, texto)
        with patch.object(temporizador, "Timer") as timer:
            temporizador.ejecutar(casos[2][1][0], {"avisar": print})
            self.assertEqual(timer.call_args.args[0], 300)
        with patch.object(abrir_programa.subprocess, "Popen") as proceso:
            abrir_programa.ejecutar(casos[3][1][0], {"config": {"programas": {"calculadora": "calc.exe"}}})
            proceso.assert_called_once_with(["calc.exe"], shell=False)

    def test_contexto(self):
        c = json.loads((config.BASE / "config.example.json").read_text("utf8"))
        c["nombre"] = "Luz"
        for modo in ("local", "api"):
            c["modo"] = modo
            with tempfile.TemporaryDirectory(dir=config.BASE) as tmp, \
                    patch.dict(os.environ, TEVO_API_KEY=uuid4().hex), \
                    patch("nucleo.cerebro.build_opener") as abrir:
                ruta = Path(tmp) / "memoria.json"
                c["conciencia"]["archivo"] = str(ruta)
                conexion = abrir.return_value.open
                mensaje = {"message": {"content": "respuesta"}}
                conexion.return_value.__enter__.return_value.read.return_value = json.dumps(
                    dict(mensaje, choices=[mensaje]))
                preguntar = enrutador.sesion(c, [])
                preguntar("¡Recuerda, que me gusta el café!")
                for i in range(8):
                    preguntar(f"pregunta {i}")
                preguntar("¿qué me gusta tomar?")
                cuerpo = json.loads(conexion.call_args.args[0].data)
                self.assertNotIn("options", cuerpo)
                mensajes = cuerpo["messages"]
                self.assertIn("Luz", mensajes[0]["content"])
                self.assertNotIn("café", mensajes[0]["content"])
                # Los hechos van como dato del usuario, antes del historial y fuera de las instrucciones.
                self.assertEqual(mensajes[1]["role"], "user")
                self.assertIn('["me gusta el café"]', mensajes[1]["content"])
                self.assertEqual([m["content"] for m in mensajes[3:-1:2]],
                                 [f"pregunta {i}" for i in range(2, 8)])
                self.assertEqual(mensajes[-1]["content"], "¿qué me gusta tomar?")
                self.assertEqual(json.loads(ruta.read_text("utf8")), ["me gusta el café"])
                preguntar("Olvida, lo del cafe.")
                preguntar("hola")
                mensajes = json.loads(conexion.call_args.args[0].data)["messages"]
                self.assertEqual(len(mensajes), 2)
                self.assertNotIn("café", json.dumps(mensajes, ensure_ascii=False))

    def test_activacion_no_es_pregunta(self):
        voz = array("h", [900, -900]*640).tobytes()
        silencio = bytes(2560)
        g = Grabacion()
        g.reiniciar()
        g.gracia = GRACIA
        for _ in range(4):  # El final de «Jarvis»
            self.assertFalse(g.completo(voz))
        for _ in range(30):  # Una pausa larga antes de preguntar
            self.assertFalse(g.completo(silencio))
        self.assertFalse(g.hay_voz)
        g.completo(voz)
        self.assertTrue(g.hay_voz)
        for frase, limpia in [("Hey Jarvis.", ""), ("Jarvis, ¿qué hora es?", "¿qué hora es?"),
                              ("¿Quién es Jarvis?", "¿Quién es Jarvis?")]:
            self.assertEqual(sin_activacion(frase), limpia)

    def test_hora_como_la_oye_whisper(self):
        hora = next(h for h in enrutador.cargar() if h[0] == "ejemplo_hora.py")
        for frase in ("¿Qué horas es?", "¿Qué horas son?", "¿Qué hora tienes?"):
            self.assertTrue(hora[1](frase), frase)
            self.assertIn("Son las", hora[2](frase, {}))
        self.assertFalse(hora[1]("¿Cuántas horas tiene un día?"))

    def test_audio(self):
        ruido = array("h", [6, -6]*640).tobytes()
        voz = array("h", [65, -65]*640).tobytes()
        g = Grabacion()
        for _ in range(80):
            g.aprender(ruido)
        g.reiniciar()
        for _ in range(50):
            self.assertFalse(g.completo(ruido))
        self.assertFalse(g.completo(voz))
        for _ in range(11):
            self.assertFalse(g.completo(ruido))
        self.assertTrue(g.completo(ruido))
        g.transcribir = Mock()
        a = Asistente(g, Mock(), Mock(), Mock())
        a.paso(boton=True)
        for _ in range(62):
            a.paso(ruido)
        self.assertEqual(a.estado, "escuchando")
        a.paso(ruido)
        self.assertEqual(a.estado, "reposo")
        g.transcribir.assert_not_called()

    def test_cuda(self):
        def fallo():
            raise RuntimeError("CUDA al recorrer")
            yield
        gpu, cpu = Mock(), Mock()
        gpu.transcribe.return_value = (fallo(), None)
        cpu.transcribe.return_value = ([Mock(text="hola")], None)
        for primero in (RuntimeError("CUDA al cargar"), gpu):
            fabrica = Mock(side_effect=[primero, cpu])
            motor = Transcriptor(fabrica, "small")
            self.assertEqual(motor.leer(b"audio"), "hola")
            self.assertEqual([x.kwargs["device"] for x in fabrica.call_args_list], ["cuda", "cpu"])

    def test_calentar(self):
        def fallo():
            raise RuntimeError("Library cublas64_12.dll is not found")
            yield
        gpu, cpu = Mock(), Mock()
        gpu.transcribe.return_value = (fallo(), None)
        cpu.transcribe.return_value = ([Mock(text="hola")], None)
        fabrica = Mock(side_effect=[gpu, cpu])
        motor = Transcriptor(fabrica, "small")
        motor.calentar(b"silencio")
        self.assertFalse(motor.cuda)
        self.assertEqual(motor.leer(b"audio"), "hola")
        self.assertEqual(fabrica.call_count, 2)

    def test_espera(self):
        from app.ventana import espera
        self.assertEqual(espera(1), ("Pensando", ""))
        self.assertEqual(espera(12.7), ("Pensando · 12 s", ""))
        self.assertIn("tardando", espera(25)[1])

    def test_errores(self):
        clave = uuid4().hex
        salida = io.StringIO()
        with patch.dict(os.environ, TEVO_API_KEY=clave), redirect_stderr(salida):
            with tempfile.TemporaryDirectory(dir=config.BASE) as tmp:
                (Path(tmp)/"rota.py").write_text("import os\nraise ValueError('fallo '+os.environ['TEVO_API_KEY'])")
                enrutador.cargar(Path(tmp))
        self.assertIn("rota.py ValueError: fallo", salida.getvalue())
        self.assertNotIn(clave, salida.getvalue())

    def test_interfaz(self):
        lienzo = Mock()
        grafo.dibujar(lienzo, ["Me gusta el café", "Estudio robótica", "Toco guitarra"], 1.5)
        for llamada in lienzo.create_text.call_args_list[:-1]:
            self.assertGreater(abs(llamada.args[0]-310), 165/2+27)
        lienzo.scale.assert_called_with("all", 0, 0, 1.5, 1.5)
        lienzo.reset_mock()
        cara.dibujar(lienzo, "hablando", 1.25)
        arco = lienzo.create_line.call_args.args
        self.assertLess(arco[3], arco[1])
        cara.dibujar(lienzo, "reposo", fase=51)
        x, y, x2, y2 = lienzo.create_oval.call_args.args
        self.assertLess(y2-y, x2-x)

    def test_bat(self):
        datos = (config.BASE/"iniciar_tevo.bat").read_bytes()
        self.assertIn(b"\r\n", datos)
        self.assertNotIn(b"\n", datos.replace(b"\r\n", b""))
