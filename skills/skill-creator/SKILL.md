---
name: skill-creator
description: Guía para diseñar, documentar, validar y publicar nuevas skills en el repositorio arggon-skills, incluyendo cómo actualizar el catálogo y instalarlas para probarlas. Úsala cuando se pida crear una skill nueva o contribuir al repositorio.
---

# Skill Creator

Guía de trabajo para añadir skills al repositorio `arggon-skills`.

## Cuándo usarla

- El usuario quiere crear una skill nueva para agentes de IA.
- El usuario quiere publicar una skill existente en este repositorio.
- Hay que revisar una skill antes de hacerla disponible mediante el instalador.

## Resumen del flujo

1. **Diseñar**: define un nombre en `kebab-case` y una descripción que diga qué hace y cuándo usarla.
2. **Crear**: genera `skills/<nombre>/SKILL.md` con frontmatter YAML (`name`, `description`) y cuerpo en Markdown.
3. **Añadir apoyo** (opcional): `references/`, `scripts/`, `assets/` dentro de la misma carpeta.
4. **Registrar**: añade la línea correspondiente a `catalog.tsv`.
5. **Probar**: instala en un directorio temporal con `./install.sh install <nombre> -d /tmp/skills-test` y revisa los archivos.
6. **Publicar**: commit y push a `main`; el instalador sirve los archivos desde `raw.githubusercontent.com`.

## Reglas importantes

- La skill debe ser **independiente**: no puede depender de otras skills ni de archivos fuera de su carpeta.
- La `description` del frontmatter es la que lee el agente para decidir si usa la skill: sé concreta.
- Todos los archivos que necesite la skill deben listarse en `catalog.tsv` (separados por comas).
- Los nombres de archivo del catálogo deben ser relativos y no contener `..`.
- Una skill nueva debe incluir al menos un caso de "cuándo usarla" y un procedimiento claro.

Consulta la guía detallada y un ejemplo completo en `references/authoring.md`.
