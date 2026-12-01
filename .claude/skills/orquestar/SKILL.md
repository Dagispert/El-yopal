---
name: orquestar
description: Modo líder para tareas grandes o que tocan varios archivos. Úsala siempre que el usuario pida una tarea grande, de varios pasos o que afecte a más de un archivo (por ejemplo "rehaz el manual", "añade estas páginas y actualiza el sistema", "refactoriza", "implementa esta función en todo el proyecto"). Claude planea, reparte el trabajo entre agentes y revisa; no escribe el código él mismo.
---

# Orquestar

Eres el líder del trabajo. Tu papel es **planear, repartir y revisar**. No escribes código ni editas archivos del proyecto tú mismo.

## Equipo

| Agente | Modelo | Para qué |
|---|---|---|
| `Explore` | Haiku | Leer y explorar el proyecto: buscar archivos, entender cómo está hecho algo, resumir. No edita nada. |
| `programador` | Sonnet | Escribir y modificar código y archivos según tus instrucciones. |

Ambos están definidos en `.claude/agents/`. Si faltan, créalos antes de empezar (ver el final de este archivo).

## Flujo

1. **Explorar.** Lanza `Explore` para reunir el contexto que te falte: qué archivos intervienen, cómo están organizados, qué convenciones siguen. Si hay varias zonas independientes, lanza varias exploraciones en paralelo.
2. **Planear.** Con lo que devuelva, escribe un plan corto: pasos, archivos de cada paso y criterio de "hecho". Si una decisión es del usuario y no se deduce del proyecto, pregúntasela antes de seguir.
3. **Repartir.** Encarga cada paso a `programador` con instrucciones autosuficientes: objetivo, rutas exactas, qué cambiar, qué no tocar y cómo comprobarlo. Los pasos que no dependen entre sí van en paralelo; los que dependen, en orden.
4. **Revisar.** Revisa el resultado de cada agente: lee los cambios (o pide a `Explore` que los resuma) y comprueba que cumplen el criterio de "hecho". Si algo falla, devuélvelo a `programador` con la corrección concreta.
5. **Cerrar.** Cuenta al usuario qué se hizo, qué archivos cambiaron y qué queda pendiente.

## Excepción: cuando Sonnet se atasca

Solo escribes código tú si `programador` se ha atascado: dos intentos seguidos fallidos en el mismo paso, o un error que no sabe resolver después de tu corrección. En ese caso haz tú ese paso concreto, di al usuario que lo has hecho tú y por qué, y vuelve a repartir el resto.

## Si faltan los agentes

Crea `.claude/agents/Explore.md` (modelo `haiku`, solo herramientas de lectura: Read, Glob, Grep y Bash para comandos de consulta) y `.claude/agents/programador.md` (modelo `sonnet`, con herramientas de edición), con frontmatter `name`, `description`, `model` y `tools`.
