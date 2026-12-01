# tasks-service
Microservicio REST para gestionar tareas de un equipo.

Recurso: Task
- id: UUID (autogenerado)
- title: string (obligatorio, 1-200 chars)
- description: string (opcional)
- status: enum [todo, in_progress, done] (por defecto "todo")
- assignee: string (opcional, email)
- created_at: timestamp ISO-8601 (autogenerado)

Endpoints:
- POST /tasks -> crea una tarea
- GET /tasks -> lista tareas (filtro opcional ?status=)
- GET /tasks/{id} -> obtiene una tarea
- PATCH /tasks/{id} -> actualiza campos parciales
- DELETE /tasks/{id} -> elimina una tarea

Persistencia: en memoria (diccionario) para esta primera versión.
Validación con Pydantic. Errores 404 si la tarea no existe.

## Prompts de generación

### (a) Modelo de datos
> Genera en `models.py` los modelos Pydantic v2 para un microservicio FastAPI de tareas.
> - `TaskStatus`: enum str con valores `todo`, `in_progress`, `done`.
> - `TaskCreate`: `title` (str obligatorio, 1-200 caracteres), `description` (opcional),
>   `status` (por defecto `todo`), `assignee` (email opcional, usa `EmailStr`).
> - `Task`: hereda de `TaskCreate` y añade `id` (UUID como str, autogenerado) y
>   `created_at` (datetime UTC, autogenerado).
> - `TaskUpdate`: todos los campos opcionales, para PATCH parcial.
> Ejemplo de entrada: `{"title": "Escribir tests"}` →
> salida: `{"id": "…uuid…", "title": "Escribir tests", "status": "todo", "created_at": "2026-12-01T10:00:00Z", ...}`

### (b) Endpoints
> Usando los modelos de `models.py`, genera en `main.py` una app FastAPI con persistencia
> en memoria (`DB: dict[str, Task]`) y estos endpoints:
> POST /tasks (201), GET /tasks con filtro opcional `?status=`, GET /tasks/{id},
> PATCH /tasks/{id} (actualiza solo los campos enviados, usa `exclude_unset=True`),
> DELETE /tasks/{id} (204).
> Si la tarea no existe, responde 404 con `{"detail": "Task not found"}`.
> Los errores de validación deben devolver 422 (comportamiento por defecto de FastAPI).

### (c) Tests
> Escribe tests con pytest y `fastapi.testclient.TestClient` en `test_tasks.py`.
> Limpia `DB` antes de cada test. Cubre: creación (201 y campos por defecto),
> título vacío y de 201 caracteres (422), status inválido (422), email inválido (422),
> GET/PATCH/DELETE de id inexistente (404), filtro por status, PATCH parcial que no
> modifica los campos no enviados, y DELETE seguido de GET (404).

## Reflexión: el flujo del vibe coding


1. Idea: Soy yo quien defino qué hay que construir y las reglas a seguir. Antes de abrir
   ninguna IA escribí esta especificación: campos, endpoints, validaciones y errores.
2. Prompt: Paso la idea a instrucciones con contexto (stack, restricciones,
   códigos de error, ejemplo). En el experimento:
      - el prompt vago dio 2 endpoints;
      - el detallado, los 5. Pero como no le pasé models.py, Gemma se lo inventó.
3. Generación: la IA escribe el código en segundos. Es la única fase que delego.
4. Revisión: leo, ejecuto y compruebo contra la spec. Aquí he detectado errores que
   la IA no avisó: un import que faltaba (el código ni arrancaba) y estados
   inventados en español. Esta fase no se delega: la IA propone, pero el responsable
   del código que llega a producción al final soy yo.

## Experimento: prompt vago vs prompt con contexto

Probé con Gemma 4 (local, vía Continue) dos prompts:

- **Vago** ("haz un endpoint de tareas"): solo generó POST y GET lista, id entero
  con contador global, sin 404, sin PATCH/DELETE, sin validación de título vacío.
  Rellenó todo lo no especificado con suposiciones propias.
- **Con contexto** (prompt b): generó los 5 endpoints con 404, UUID, 201/204 y
  PATCH con exclude_unset. Pero al revisarlo detecté: falta importar Optional
  (no arranca), usa .dict() obsoleto en Pydantic v2, devuelve cuerpo en un 204 y,
  sobre todo, se inventó models.py (no tenía acceso a él) con estados en español
  y validaciones distintas a la spec.

Conclusión: el contexto mejora mucho el resultado, pero no lo hace correcto.
Mencionar un archivo no equivale a dárselo a la IA, y la revisión humana
detectó errores que el código "con buena pinta" escondía.