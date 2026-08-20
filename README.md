# Agente de pedidos con LangGraph

Ejercicio de un agente ReAct cíclico con `StateGraph(MessagesState)`, dos
herramientas simuladas, un LLM OpenAI vinculado mediante `bind_tools`, memoria
SQLite y una prueba que verifica al menos dos invocaciones de herramientas.

## Requisitos

- Python 3.12 o posterior
- Poetry
- Una API key de OpenAI para ejecutar la demo real (la prueba no la necesita)

## Instalación

```bash
poetry install
cp .env.example .env
```

En PowerShell, copiá el archivo con `Copy-Item .env.example .env`. Después editá
`.env` y asigná `OPENAI_API_KEY`. El SDK obtiene la clave desde esa variable; el
archivo `.env` está ignorado por Git.

## Ejecutar

```bash
poetry run agente-pedidos
```

Pregunta sugerida:

```text
¿Cuántos pedidos tuvo el cliente 102, cuál fue el total y el último?
```

La ejecución usa `thread_id="demo-cliente-102"`, `recursion_limit=12`, guarda el
estado en `checkpoints.sqlite` y escribe la traza real en
`traces/ultima_ejecucion.json`. Volvé a ejecutar y preguntá “¿Y el último?” para
comprobar que la sesión se recuerda.

## Prueba multi-paso

```bash
poetry run pytest -q
```

La prueba usa un modelo guionado local (sin red ni costo) y comprueba el camino:

```text
modelo -> buscar_cliente -> modelo -> buscar_pedidos -> modelo -> END
```

También hace un segundo turno con el mismo `thread_id` y verifica que el historial
persistido se conserva. `traces/ejemplo.json` incluye una traza de entrega legible.

## Estructura

- `src/agente_pedidos/graph.py`: grafo, nodo de modelo, `ToolNode` y `tools_condition`.
- `src/agente_pedidos/tools.py`: base simulada y herramientas con `@tool`.
- `src/agente_pedidos/main.py`: OpenAI, `SqliteSaver`, configuración y traza.
- `tests/test_graph.py`: prueba determinista multi-paso y memoria por sesión.

## Publicación segura

Antes de publicar, ejecutá `git status` y confirmá que `.env` y los archivos
`*.sqlite` no estén versionados. No reemplaces `.env.example` por una clave real.

