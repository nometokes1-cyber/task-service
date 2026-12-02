# CURSOR.md — Observaciones con Cursor

Herramienta: Cursor (aplicación independiente, plan gratuito, modelo Grok 4.7), en la rama `feature/priority`.

## Prompt
"Añade un campo priority (enum: low, medium, high; por defecto medium) al modelo Task.
Actualiza el modelo en models.py, soporta filtrar por priority en GET /tasks de main.py,
y añade un test en test_tasks.py."

## Qué archivos modificó
`models.py`, `main.py` y `test_tasks.py`. Nada fuera de esos tres (comprobado con `git status`).

## Coherencia entre archivos
- El enum `TaskPriority` de `models.py` es el mismo que importa `main.py`, y los tests usan valores válidos del mismo enum.
- Añadió `priority` a `TaskUpdate` sin que lo pidiera, necesario para que el PATCH pueda cambiarla.
- El filtro `?priority=` se aplica junto con `?status=`, así que se pueden combinar.
- Resultado: 19 tests en verde tras el cambio de Cursor (17 anteriores + 2 nuevos).

## Cambios no pedidos
- Añadió la aserción `priority == "medium"` en `test_create_task_with_defaults`.
- Añadió un caso `priority: "invalid"` al test parametrizado de 422.
- Quitó espacios en blanco sobrantes en `list_tasks`.

## Cambios que ajusté yo
- Cursor dejó `models.py` sin salto de línea final: lo añadí a mano.
- Detecté un hueco: añadió `priority` a `TaskUpdate` pero ningún test comprobaba el PATCH. Añadí `test_patch_task_priority` (20 tests en verde).

## @-mentions vs contexto automático

Probé el mismo cambio (campo opcional `due_date` con PATCH) de dos formas:
- **Sin @:** 24 s. Cursor localizó solo los archivos relevantes, tocó `models.py` y
  `test_tasks.py`, y añadió un test aunque no se lo pedí.
- **Con @models.py @main.py @test_tasks.py:** 23 s. Antes de editar comprobó con grep
  que `due_date` no existía ya. Mismo resultado, y el test lo añadió por petición explícita.

Conclusión: en un proyecto pequeño el contexto automático basta y el resultado fue el mismo.
Las @-menciones dan control y previsibilidad (sé exactamente qué ve el modelo), y serían
más importantes en un repositorio grande. En ambos casos Cursor detectó que `main.py`
no necesitaba cambios porque el PATCH ya aplica `exclude_unset` sobre `TaskUpdate`.

Los cambios de `due_date` fueron solo un experimento y los descarté (`git restore .`);
no forman parte del PR.