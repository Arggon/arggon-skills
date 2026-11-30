---
name: hello-world
description: Skill mínima de ejemplo que muestra el formato y la estructura de una skill instalable desde arggon-skills. Úsala como plantilla para crear nuevas skills.
---

# Hello World

Esta es la skill más simple del repositorio `arggon-skills`. No hace nada especial: sirve como referencia para entender cómo se estructura una skill y comprobar que el instalador funciona.

## Cuándo usarla

- Para verificar que la instalación funcionó: tras instalarla debe existir `.agentes/skills/hello-world/SKILL.md`.
- Como punto de partida al crear una skill nueva.

## Estructura de una skill

Toda skill consta de:

1. Una carpeta en `skills/<nombre>/`.
2. Un archivo `SKILL.md` con frontmatter YAML que incluye al menos `name` y `description`.
3. Opcionalmente, archivos de apoyo (por ejemplo `references/`, `scripts/`, `assets/`).

El campo `description` debe explicar **qué hace** y **cuándo usarla**, porque es lo que el agente lee para decidir si invoca la skill.

## Comprobación

Tras instalar con:

```bash
arggon-skills install hello-world
```

el resultado esperado es:

```text
./.agentes/skills/hello-world/SKILL.md
```

Con `--global` el mismo archivo queda en `~/.agentes/skills/hello-world/SKILL.md`.
