# COMPARATIVA.md — Copilot, Cursor, Claude y Gemma local

| Criterio | GitHub Copilot (Free) | Cursor (gratis, Grok 4.7) | Claude (chat web) | Gemma 4 (local, Continue) |
|---|---|---|---|---|
| Alcance de contexto | Archivo abierto (autocompletado); en Chat, los archivos que adjuntas | Todo el repo indexado; también acepta @-menciones | Solo lo que pego en el chat | Solo lo que adjunto con @archivo; ventana pequeña |
| Mejor para… | Boilerplate y patrones repetitivos (modelos, CRUD) | Cambios que atraviesan varias capas | Explicar, analizar y razonar | Trabajo offline, privado y sin coste |
| Edición multiarchivo | Limitada; en modo Agent mejora | Muy buena: tocó `models.py`, `main.py` y tests de forma coherente | No edita archivos: propone y yo aplico | Propone, pero lo aplico a mano |
| Análisis de arquitectura | Básico | Bueno | Muy bueno: capas, riesgos y el bug del `null` en PATCH | Superficial |
| Debugging de stack traces | Posible en chat, no lo probé | Posible, no lo probé | Excelente: causa raíz, código muerto y corrección mínima | No lo probé |

## Evidencia de mi experiencia
- **Copilot:** acertó en `models.py`, pero en `main.py` repitió `try/except` que convertía el 404 en 500 y acabó inventando ~12 endpoints. Copia el estilo del archivo abierto.
- **Cursor:** añadió `priority` en tres archivos, incluyó `TaskUpdate` sin pedírselo y dejó 19 tests en verde. Faltó un test del PATCH, que añadí yo.
- **Claude:** detectó riesgos de producción y un bug real (PATCH con `null`), que verifiqué en Swagger.
- **Gemma local:** con el prompt vago hizo solo 2 endpoints; con el detallado, un `models.py` inventado porque no vio el archivo.

## Conclusión
No compiten: se combinan por fase. Copilot para escribir código repetitivo, Cursor para cambios que cruzan archivos, Claude para entender y depurar, y Gemma cuando importa la privacidad o no hay conexión. En todas, la revisión humana fue imprescindible.