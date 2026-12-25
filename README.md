# Tevo App DIY

Asistente educativo de Dalor Corp para Windows 10 y 11. Puedes practicar con la consola, modificar habilidades en Python y explorar una interfaz de dos ojos con memoria local. Licencia [CC BY-NC-SA 4.0](LICENSE.md), uso no comercial.

## Primer arranque

1. Instala Python 3.11 de 64 bits desde python.org. Marca **Add python.exe to PATH** y conserva pip y Tcl/Tk.
2. Abre esta carpeta en el Explorador. Escribe `cmd` en la barra de dirección y pulsa Entrar. Comprueba con `python --version` que aparece 3.11.
3. Ejecuta `python tevo.py --texto`. Escribe «dime la hora», «recuerda que me gusta el café», «¿qué recuerdas de mí?» y «olvida lo del café». Termina con `salir`. Estas frases funcionan sin instalar paquetes ni configurar un modelo.
4. En esa consola ejecuta `copy config.example.json config.json` si aún no existe. Ábrelo con el Bloc de notas y elige uno de los caminos siguientes. Guarda en UTF-8. Si falta el archivo se usan los valores del ejemplo.
5. Prueba la interfaz con `python tevo.py --demo`. Recorre cinco estados con datos ficticios. Cierra la ventana con la X.
6. Para usar voz, haz doble clic en `iniciar_tevo.bat`. La primera vez crea .venv e instala los paquetes. Hace falta conexión para obtener las dependencias y los modelos de activación y transcripción. El inicio puede tardar. En siguientes arranques puedes usar también `.venv\Scripts\python tevo.py`.
7. Cuando esté listo, di «Hey Jarvis» y espera a que indique «Escuchando». Haz la pregunta y deja una pausa. El botón flotante permite empezar o terminar la grabación con un clic, arrastrarlo y recuperar la ventana con doble clic.

## Camino A · local

Instala Ollama para Windows, ábrelo y ejecuta `ollama pull qwen2.5:3b`. Deja `"modo": "local"`. Si ya tienes otro modelo de chat, consulta `ollama list` y copia su nombre exacto en `local.modelo`. Ollama elige el dispositivo. Whisper intenta usar CUDA y cambia a CPU si falla al cargar o transcribir. El clima sí consulta internet si configuras una ciudad.

## Camino B · API

Cambia el modo a `api`. Sustituye `api.base_url` por la URL HTTPS del proveedor hasta la versión, por ejemplo /v1, y `api.modelo` por el identificador que te ofrezca. Solo se admite HTTP en el equipo local. En Windows busca «Editar las variables de entorno de esta cuenta», crea la variable de usuario TEVO_API_KEY y coloca allí la clave. Abre una consola nueva. El campo `api.api_key_env` contiene únicamente el nombre de la variable.

**En modo API, cada consulta al modelo envía al proveedor la pregunta, todos los hechos guardados y hasta seis turnos anteriores de la sesión.** El proveedor puede cobrar y conservar datos según sus condiciones. La transcripción se hace en el PC. El historial vive en RAM y los hechos explícitos se guardan en disco. Guarda en privado config.json y datos/.

El campo `nombre` cambia la identidad del asistente en la ventana y en las instrucciones del modelo. La palabra de activación se configura aparte. Prueba «¿Qué hora es ahora?», «¿Qué día es hoy?», «Avísame en cinco minutos» o «Ábreme la calculadora».

## Si algo falla

- Ejecuta `python tevo.py --revisar` con el mismo Python que usas para arrancar. Si usaste el BAT, ejecuta `.venv\Scripts\python tevo.py --revisar`. Si faltan paquetes, usa ese mismo intérprete con `-m pip install -r requirements.txt`.
- Si falla la ventana, prueba `python -m tkinter` y repara Tcl/Tk con el instalador. Para el audio revisa los permisos de micrófono, la salida predeterminada y las voces de español de Windows.
- Si se queda en «Pensando», mira los segundos junto al estado. La primera pregunta carga el modelo, y otra aplicación que use Ollama a la vez lo hace esperar. A los 90 segundos avisa que no pudo consultarlo.
- Si falla el modelo local, comprueba que Ollama esté abierto y que el nombre coincida. Para API verifica la URL y la variable en una sesión nueva. Si el JSON falla, compara comas, comillas y nombres con el ejemplo.
- Para ejecutar las pruebas locales usa `python -m unittest discover pruebas`.

Se verificaron en Windows 11 con Python 3.11 la instalación, la consola, Ollama, la ventana, la detección de «Hey Jarvis», la transcripción y la voz con frases sintetizadas, una conversación con micrófono y parlante reales, y el protocolo del Desk con un cliente simulado. Quedan pendientes la API externa, el clima y el dispositivo físico. Whisper usa la tarjeta NVIDIA solo si están instaladas las bibliotecas CUDA 12; si no, avisa en la consola y sigue en el procesador. Consulta [arquitectura](docs/arquitectura.md) y [habilidades](docs/habilidades.md).
