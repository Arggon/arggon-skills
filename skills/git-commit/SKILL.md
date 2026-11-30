---
name: git-commit
description: Genera mensajes de commit siguiendo la convención Conventional Commits a partir de los cambios del working tree o de un diff. Úsala cuando el usuario pida ayuda para escribir un mensaje de commit.
---

# Git Commit (Conventional Commits)

Ayuda a producir mensajes de commit claros, consistentes y procesables por herramientas automáticas.

## Cuándo usarla

- El usuario pide un mensaje de commit.
- Hay cambios preparados (`git diff --cached`) o modificaciones sin preparar y se quiere resume lo que cambia.
- Se quiere mantener un historial consistente con `feat:`, `fix:`, `docs:`, etc.

## Formato

```text
<tipo>[ámbito opcional]: <descripción>

[cuerpo opcional]

[pie opcional, p. ej. BREAKING CHANGE: ... o Refs: #123]
```

### Tipos permitidos

| Tipo | Uso |
| --- | --- |
| `feat` | Nueva funcionalidad. |
| `fix` | Corrección de un bug. |
| `docs` | Solo documentación. |
| `style` | Formato, espacios, punto y coma; sin cambio de comportamiento. |
| `refactor` | Reestructuración de código sin cambiar comportamiento. |
| `perf` | Mejora de rendimiento. |
| `test` | Añadir o corregir tests. |
| `build` | Cambios en el sistema de build o dependencias. |
| `ci` | Cambios en la configuración de CI. |
| `chore` | Tareas de mantenimiento varias. |
| `revert` | Revertir un commit anterior. |

## Procedimiento

1. Ejecuta `git status --short` y `git diff --cached` (o `git diff` si nada está preparado).
2. Identifica el cambio principal y elige un único tipo. Si hay varios tipos, prefiere el más relevante o pregunta al usuario.
3. Escribe la descripción en imperativo, minúscula, sin punto final y con menos de 72 caracteres.
4. Añade cuerpo solo si el "por qué" no es evidente; envuelve el texto a 72 columnas.
5. Añade pie solo para `BREAKING CHANGE` o referencias a issues.
6. Muestra el mensaje propuesto al usuario; **no hagas `git commit` salvo que te lo pida explícitamente**.

## Ejemplo

```text
feat(installer): añadir flag --global para instalación a nivel de usuario

Permite instalar skills en ~/.agentes/skills/ en lugar del directorio
del proyecto, usando la misma interfaz de línea de comandos.

Refs: #12
```
