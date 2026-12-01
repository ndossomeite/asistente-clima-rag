# Asistente clima RAG

API en Python (FastAPI) que responde preguntas usando **solo** unos documentos propios (técnica RAG) y un modelo de lenguaje **local** con Ollama. Incluye además un endpoint que lee y valida un CSV de mediciones.

Proyecto de portfolio. Los documentos de `docs/` y los datos de `data/` son textos breves y datos **sintéticos** de ejemplo, no datos oficiales.

## Cómo funciona

1. `app/retrieval.py`: divide los documentos en fragmentos y los puntúa con **BM25** (implementado a mano).
2. `app/rag.py`: toma los 3 fragmentos más relevantes, los mete en un prompt y le pide al modelo que responda solo con ese contexto. Si no hay fragmentos relevantes, **no llama al modelo**.
3. `app/llm.py`: cliente HTTP de Ollama (`/api/generate`). Si el modelo no está disponible, la API devuelve 503.
4. `app/datos.py`: lee el CSV con validación (pydantic); informa de las líneas erróneas en vez de fallar.

## Ejecutar

```bash
python -m venv .venv && source .venv/bin/activate   # en Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Modelo local (https://ollama.com)
ollama pull llama3.2
ollama serve            # si no está ya en marcha

uvicorn app.main:app --reload   # o simplemente: python run.py
```

En Windows también puedes hacer doble clic en `ejecutar.bat` (crea el entorno, instala y arranca).

Interfaz de la aplicación en http://localhost:8000 (y documentación técnica en http://localhost:8000/docs)

```bash
curl -X POST localhost:8000/preguntar -H "content-type: application/json" \
     -d '{"pregunta": "¿A qué temperatura conviene poner el aire acondicionado?"}'
curl localhost:8000/datos/resumen
```

Variables opcionales: `OLLAMA_HOST`, `OLLAMA_MODEL`, `DATOS_CSV`.

## Tests

```bash
pytest
```

Los tests usan un modelo simulado, así que no necesitan Ollama.

## Docker

```bash
docker build -t asistente-clima-rag .
docker run -p 8000:8000 asistente-clima-rag
```
(Ollama sigue ejecutándose en tu máquina; el contenedor lo alcanza vía `host.docker.internal`.)

## Limitaciones

- BM25 busca por palabras, no por significado (no entiende sinónimos). Mejora posible: embeddings.
- Solo 4 documentos de ejemplo; sin base de datos vectorial.
- La calidad de la respuesta depende del modelo local elegido.
