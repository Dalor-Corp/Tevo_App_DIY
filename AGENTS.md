# AGENTS.md — Instrucciones para IAs en Tevo App DIY

Este repositorio es **Tevo App DIY**: un esqueleto abierto y educativo de **Dalor Corp** (licencia **CC BY-NC-SA 4.0**, uso no comercial).

## Qué es (y qué NO es)

- El asistente de este repo se llama **Tevo** (`T-E-V-O`), con cara simple de **dos ojitos**.
- **No** es Trebor App comercial: no copies prompts privados, firmas digitales, sistema de **Iris**, **Trebor Store**, **Trebor Tutores**, bot de Telegram ni código de `trebor-app/`.
- El objetivo es mantener una arquitectura **pequeña, legible y fácil de modificar** por estudiantes y makers.

## Principios de arquitectura

1. **Carpeta `habilidades/` simple:** cada habilidad es un script Python independiente con una función `puede_responder(texto)` y `ejecutar(texto, contexto)`. Sin sistema de plugins complejo ni firmas.
2. **Dos caminos compatibles:** toda consulta que no resuelva una habilidad local pasa al proveedor LLM configurado en `config.json` (`"modo": "local"` para Ollama o `"modo": "api"` para una API compatible con OpenAI con clave del usuario).
3. **Notch minimalista:** el Notch flotante solo activa/detiene escucha y abre la ventana principal. No añade caja de chat escrita ni paneles complejos.
4. **Tevo Conciencia (grafo 2D):** almacena únicamente hechos cortos en JSON o SQLite local, sin motores vectoriales pesados obligatorios.
5. **Reutilización de hardware DIY:** conserva compatibilidad WebSocket con el firmware ESP32-S3 de Tevo Desk DIY v1 (antes Trebor Desk DIY).
6. **Sin credenciales en git:** nunca escribas claves de API, correos ni contraseñas en archivos rastreados. Usa `config.json` ignorado por git o variables de entorno.

## Archivos clave

- `docs/arquitectura.md`: flujo completo del cerebro de Tevo.
- `docs/habilidades.md`: contrato y ejemplos para crear habilidades.
- `habilidades/ejemplo_hora.py`: plantilla mínima.
- `config.example.json`: esquema de configuración.

## Idioma y estilo

- Documentación, comentarios y mensajes al usuario en **español**.
- Finales de línea **LF**.
- Si agregas una habilidad, explica brevemente en su cabecera qué frases la activan y qué dependencias extra necesita.
