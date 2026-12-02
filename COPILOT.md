# COPILOT.md — Observaciones con GitHub Copilot

Herramienta: GitHub Copilot Free en VS Code (autocompletado con comentarios-guía).

## Caso 1: la sugerencia fue correcta — `models.py`
Escribí un comentario-guía describiendo `TaskCreate` (título 1-200, descripción
opcional, status por defecto `todo`, assignee email opcional) y Copilot generó el
modelo completo y correcto: `Field(min_length=1, max_length=200)`, `EmailStr`,
enum de estados y `default_factory` en `id` y `created_at`.
**Por qué funcionó:** el comentario era preciso y el patrón (un modelo Pydantic)
es muy habitual. Aun así lo revisé, y comprobé con un script que dos tareas
distintas tenían ids distintos.

## Caso 2: tuve que corregirla — `main.py`

**Intento 1.** Copilot envolvió los endpoints en `try/except Exception` y devolvía
`{"error": "Task not found"}` con código 200 en vez de un 404. Además usaba `.dict()`
(obsoleto en Pydantic v2), no tipaba los retornos y faltaba importar `HTTPException`.

**Intento 2.** Tras reescribir el comentario, cambió a `raise HTTPException`, pero
dentro del mismo `try/except Exception`: el `except` atrapaba mi propio 404 y lo
convertía en un 500. Además generó `@app.put` en lugar de `@app.patch`, modificó
la tarea con `setattr` (saltándose la validación) y no generó el DELETE.

**Intento 3.** Al seguir aceptando sugerencias, Copilot inventó unos 12 endpoints
que nadie pidió (contadores, filtros por assignee, `DELETE /tasks` que borra todo),
CORS con `allow_origins=["*"]`, y un bug de orden de rutas (`/tasks/count` quedaba
después de `/tasks/{task_id}`).

**Corrección final:** borré las estrcturas de las funciones, escribí cada endpoint con
un comentario explícito (sin try/except, `model_dump`, 404 con `HTTPException`)
y usé una versión de referencia revisada. Resultado: exactamente 5 endpoints.

## Verificación
Probé la versión final en Swagger (`/docs`): POST → 201, GET inexistente → 404,
PATCH parcial conserva los campos no enviados, título vacío → 422, DELETE → 204.

## Lecciones
- Copilot imita el estilo del archivo abierto: el mal patrón genera errores en la generacion de futuros patrones.
- No sabe cuándo parar: si se aceptan sugerencias en cadena, amplía el alcance y si es necesariio inventa.
- Un comentario explícito mejora el resultado, pero la revisión sigue siendo mía.

## Parte C: refactor y tests con Copilot Chat
- **Refactor `get_or_404`:** con un prompt acotado ("No cambies nada más") el diff salió
  limpio a la primera. Lo revisé línea a línea antes de pulsar "Mantener".
- **Tests:** generó 11 tests con `parametrize` y cubrió los casos pedidos. Pasaron a la primera,
  pero los ejecuté yo con `pytest -v`.
- **Casos límite:** el primer intento no llegó a enviarse (el prompt quedó sin mandar),
  lo repetí y añadió 6 tests más, incluyendo comprobar que una tarea no cambia tras un PATCH
  rechazado (422). Resultado: 17 passed.
- **Modo Agent:** Copilot ejecutó los tests por su cuenta, pero la verificación que cuenta
  es la que hice yo.