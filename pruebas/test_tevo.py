import json
import os
import subprocess
import sys
import tempfile
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from threading import Thread
from unittest.mock import Mock, patch
from uuid import uuid4

from nucleo import cerebro, conciencia, config, enrutador, esp32
from nucleo.asistente import Asistente
from habilidades.ejemplo_hora import puede_responder


class Caso(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=config.BASE)
        self.addCleanup(tmp.cleanup)
        self.p = Path(tmp.name) / "config.json"
        self.c = json.loads((config.BASE / "config.example.json").read_text("utf8"))

    def test_config(self):
        self.assertEqual(config.cargar(self.p), self.c)
        self.p.write_text('{"local":{"modelo":"otro"}}')
        self.assertEqual(config.cargar(self.p)["local"]["whisper_modelo"], "small")
        for mal in ("{", "[]", '{"modo":"otro"}', '{"conciencia":{"max_nodos":0}}',
                    '{"api":{"base_url":"http://ejemplo.invalid"}}'):
            self.p.write_text(mal)
            self.assertRaises(ValueError, config.cargar, self.p)

    def test_hora(self):
        for t in ["ahora", "una hora de clase", "hora de salir"]:
            self.assertFalse(puede_responder(t))
        for t in ["¿Qué hora es?", "dime la hora", "qué fecha es hoy"]:
            self.assertTrue(puede_responder(t))

    def test_habilidades(self):
        self.c["conciencia"]["archivo"] = str(self.p.parent / "memoria.json")
        (self.p.parent / "a.py").write_text("raise RuntimeError")
        (self.p.parent / "b.py").write_text("def puede_responder(t): return True\ndef ejecutar(t,c): return 1/0")
        lista = enrutador.cargar(self.p.parent) + enrutador.cargar()
        self.assertIn("Son las", enrutador.responder("dime la hora", self.c, lista))
        self.assertIn("autorizado", enrutador.responder("abre calc.exe", self.c, lista))

    def test_memoria(self):
        def decir(t):
            return conciencia.responder(t, self.p, 2)
        decir("Recuerda que me gusta el café")
        self.assertIn("café", decir("¿Qué recuerdas de mí?"))
        decir("olvida lo del café")
        self.assertEqual(conciencia.leer(self.p), [])
        for letra in "abc":
            decir("recuerda que " + letra)
        self.assertEqual(conciencia.leer(self.p), ["b", "c"])
        self.p.write_text("{")
        self.assertEqual(conciencia.leer(self.p), [])
        self.assertEqual(next(self.p.parent.glob("*.json")).read_text(), "{")

    def test_grafo(self):
        from app.grafo import dibujar
        lienzo = Mock()
        conciencia.responder("Recuerda que me gusta el café", self.p, 80)
        dibujar(lienzo, conciencia.leer(self.p))
        self.assertEqual(lienzo.create_text.call_args_list[0].kwargs["text"], "me gusta el café")
        conciencia.responder("olvida lo del café", self.p, 80)
        lienzo.reset_mock()
        dibujar(lienzo, conciencia.leer(self.p))
        self.assertEqual(lienzo.create_text.call_count, 1)

    def test_estados(self):
        oido, voz, estados = Mock(), Mock(), []
        a = Asistente(oido, str, voz, lambda e, t: estados.append(e))
        oido.transcribir.return_value = "Hola"
        a.paso(b"a")
        a.paso(b"b")
        self.assertEqual(estados, ["reposo", "escuchando", "pensando", "hablando", "reposo"])
        voz.assert_called_once_with("Hola")
        voz.side_effect = RuntimeError
        a.paso(boton=True)
        a.paso(b"c")
        self.assertEqual(a.estado, "error")

    def test_desk(self):
        a, ws = Mock(), Mock()
        for dato in ["{", "[]", '{"tipo":"otro"}', bytes(2561), bytes(5)]:
            esp32.recibir(a, dato)
        a.paso.assert_not_called()
        esp32.recibir(a, '{"tipo":"boton"}')
        a.paso.assert_called_with(boton=True)
        esp32.recibir(a, bytes(2560))
        a.paso.assert_called_with(bytes(2560))
        ws.recv.return_value = '{"tipo":"fin_audio"}'
        esp32.reproducir(ws, bytes(6400), a)
        self.assertEqual(ws.send.call_count, 3)
        ws.send.assert_called_with('{"tipo":"audio_fin"}')


class Servidor(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.historial.append((self.path, d, self.headers.get("Authorization")))
        if "think" in d or d["model"] == "error":
            self.send_error(400, self.headers.get("Authorization", "think"))
            return
        self.send_response(200)
        self.end_headers()
        mensaje = {"message": {"content": "respuesta"}}
        self.wfile.write(json.dumps(mensaje if self.path == "/api/chat" else {"choices": [mensaje]}).encode())


class HTTP(unittest.TestCase):
    def setUp(self):
        s = HTTPServer(("127.0.0.1", 0), Servidor)
        s.historial = []
        self.s = s
        Thread(target=s.serve_forever, args=(.01,), daemon=True).start()
        self.addCleanup(s.server_close)
        self.addCleanup(s.shutdown)
        self.url = f"http://127.0.0.1:{s.server_port}"
        self.c = json.loads((config.BASE / "config.example.json").read_text("utf8"))
        self.c["local"]["ollama_url"] = self.url

    def test_local(self):
        self.assertEqual(cerebro.consultar(self.c, "hola"), "respuesta")
        primero, segundo = self.s.historial
        self.assertIs(primero[1]["think"], False)
        self.assertNotIn("think", segundo[1])

    def test_api(self):
        self.c["modo"] = "api"
        self.c["api"]["base_url"] = self.url + "/v1"
        valor = uuid4().hex
        with patch.dict(os.environ, TEVO_API_KEY=valor):
            self.assertEqual(cerebro.consultar(self.c, "hola"), "respuesta")
            ruta, _, cabecera = self.s.historial[0]
            self.assertEqual(ruta, "/v1/chat/completions")
            self.assertEqual(cabecera, "Bearer " + valor)
            self.c["api"]["modelo"] = "error"
            error = cerebro.consultar(self.c, "hola")
            self.assertIn("400", error)
            self.assertNotIn(valor, error)

    def test_desconectado(self):
        self.s.shutdown()
        self.s.server_close()
        self.assertIn("conexión", cerebro.consultar(self.c, "hola"))

    def test_consola(self):
        with tempfile.TemporaryDirectory(dir=config.BASE) as carpeta:
            p = Path(carpeta)
            self.c["conciencia"]["archivo"] = f"datos/{p.name}/memoria.json"
            (p / "config.json").write_text(json.dumps(self.c))
            # Cambia únicamente la ruta de configuración del proceso de prueba.
            codigo = "import tevo; leer=tevo.cargar; from pathlib import Path; tevo.cargar=lambda:leer(Path('config.json')); tevo.principal()"
            salida = subprocess.run([sys.executable, "-B", "-S", "-X", "utf8", "-c",
                                     f"import sys;sys.path.insert(0,{str(config.BASE)!r});" + codigo, "--texto"],
                                    input="hola\nsalir\n", cwd=p, capture_output=True, encoding="utf8", timeout=10)
            self.assertIn("respuesta", salida.stdout, salida.stderr)
