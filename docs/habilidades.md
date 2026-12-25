# Habilidades locales

Crea un archivo .py en habilidades/ y reinicia Tevo. Revisa el código antes de añadirlo porque tendrá los permisos de tu cuenta. Usa nombres de archivo en minúsculas. La primera respuesta válida en orden alfabético gana. Los errores de carga o ejecución se anuncian y se pasa a la siguiente.

```python
"""Responde a «saluda». Solo biblioteca estándar."""

def puede_responder(texto):
    return texto.lower().strip() == "saluda"

def ejecutar(texto, contexto):
    return "¡Hola!"
```

Las habilidades incluidas comparan frases con `normalizar` de `nucleo.texto`. Esta función elimina signos, unifica mayúsculas y vocales acentuadas y conserva la ñ. La memoria guarda el texto original del hecho.

El contexto incluye `config` con la configuración y `avisar`, una función que recibe una frase. En consola imprime el aviso y en escritorio lo muestra con un sonido de Windows.

- «¿Qué hora es?» y «dime la fecha» consultan el reloj del PC.
- «Temporizador de 5 minutos» y «Avísame en cinco minutos» admiten cifras en segundos, minutos u horas. En letras se reconocen del cero al veinte y las decenas hasta sesenta. El aviso solo dura mientras Tevo esté abierto.
- «Abre calculadora» o «Ábreme la calculadora» busca el alias en programas. Configura alias en minúsculas y ejecutables .exe de confianza, preferiblemente con ruta absoluta y barras /, sin argumentos. La frase nunca se ejecuta como comando.
- «Clima» o «¿Qué clima hace hoy?» consulta la temperatura con [Open-Meteo](https://open-meteo.com/) si ciudad tiene valor. Envía el nombre y después las coordenadas del primer resultado a sus servicios de geocodificación y pronóstico.
