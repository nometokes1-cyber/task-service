# CLAUDE.md — Análisis con Claude

## Cómo lo usé
Le pasé `models.py` y `main.py` y le pedí: "Explica la arquitectura de este servicio,
sus capas, y qué riesgos tiene para producción."

## Arquitectura
Servicio FastAPI de una sola capa efectiva: rutas, lógica de negocio y persistencia
conviven en `main.py`; los modelos Pydantic están en `models.py`. La persistencia es
un diccionario global en memoria.

## Riesgos detectados para producción
- Persistencia en memoria: se pierde al reiniciar y no funciona con varios workers.
- Sin autenticación ni autorización.
- Sin paginación en `GET /tasks`.
- Concurrencia: dict global sin protección; el PATCH puede perder actualizaciones.
- Sin logging, health check, rate limiting ni CORS.
- Estado global acoplado a los tests (`DB.clear()`).
- PATCH acepta `null` en `title` y `model_copy` no revalida (ver abajo).

## Hallazgo verificado por mí
Claude señaló que `PATCH` aceptaba `{"title": null}` porque `TaskUpdate.title` es
`Optional[str]`, `exclude_unset` lo incluye y `model_copy(update=...)` no revalida.
Lo comprobé en Swagger: respondió **200 con `"title": null`**, incumpliendo la regla
de 1-200 caracteres. (Una primera prueba con `"null"` entre comillas no demostraba nada:
era un string válido; repetí con `null` real.)

## Mejoras propuestas
Repositorio con SQLite/SQLModel y capa de servicio, autenticación, paginación,
rechazar `null` en campos no anulables del PATCH, y observabilidad básica.

## Debugging con stack trace

Introduje deliberadamente un bug en `get_or_404` (`DB.get(task_id)` → `DB[task_id]`) y
`GET /tasks/no-existe` pasó de 404 a **500**. Le pasé a Claude el traceback completo y la
función. Identificó la causa raíz: `DB[...]` lanza `KeyError` (no capturado), mientras que
`DB.get(...)` devuelve `None`, que sí se maneja con un 404. Señaló además que el
`if task is None` quedaba como código muerto. Corrección mínima: volver a `DB.get()`.
Verifiqué la respuesta contra el traceback: las líneas de `main.py` (línea 11 y
`KeyError: 'no-existe'`) coinciden con su explicación. Descarté el bug con `git restore`.

## Reto 3: CI con IA (GitHub Actions)
- Pedí a Gemma (local, vía Continue) un workflow de pytest. Generó un YAML casi correcto, pero con dos problemas: incluía `master` en las ramas (el proyecto solo usa `main`) y una instalación de dependencias sin comillas en `pydantic[email]`, que en bash puede fallar porque los corchetes se interpretan como patrón.
- Lo corregí a mano y usé la versión completa que ya tenía.
- Primer intento en GitHub: **fallo**. Causa: `cache: pip` en `setup-python` busca un `requirements.txt` o `pyproject.toml`, y el proyecto no tiene ninguno. El log del paso lo indicó con claridad: "No file ... matched to [requirements.txt or pyproject.toml]".
- Quité `cache: pip`, subí el cambio y el segundo run pasó en verde (19 s).
- Aviso no bloqueante: GitHub avisa de que `actions/checkout@v4` y `actions/setup-python@v5` usan Node.js 20, deprecado. Es una advertencia, no un error.
- Mejora pendiente: añadir `requirements.txt` para que las versiones de dependencias sean reproducibles en CI.
- Lección: la IA genera YAML plausible, pero hay que validarlo ejecutándolo. El log de GitHub fue la verificación real.