# Guía detallada para escribir skills

## Frontmatter

```yaml
---
name: mi-skill
description: Qué hace la skill y cuándo debe usarla el agente. Máximo recomendado: 200 caracteres.
---
```

- `name`: `kebab-case`, coincide con el nombre de la carpeta y con la entrada del catálogo.
- `description`: empieza con un verbo en infinitivo o con "Guía para..."; menciona el caso de uso.

## Cuerpo

Estructura recomendada:

1. `# Título` — el mismo nombre de la skill.
2. `## Cuándo usarla` — situaciones concretas que disparan su uso.
3. `## Procedimiento` o `## Instrucciones` — pasos numerados y verificables.
4. `## Ejemplo` — un caso real de entrada y salida.
5. `## Restricciones` — lo que la skill **no** debe hacer.

Escribe en imperativo y evita explicaciones largas: el agente ya tiene contexto.

## Ejemplo completo de SKILL.md

```markdown
---
name: formatear-markdown
description: Aplica un estilo consistente de Markdown a un documento (títulos, listas, saltos de línea). Úsala cuando el usuario pida limpiar o normalizar un archivo Markdown.
---

# Formatear Markdown

## Cuándo usarla
- El usuario pide normalizar la estructura de un `.md`.

## Procedimiento
1. Lee el archivo completo.
2. Usa un único `#` para el título principal.
3. Separa secciones con `##` y deja una línea en blanco alrededor de cada bloque.
4. Convierte listas a `-` y respeta el idioma original.
5. Muestra un resumen de los cambios; no sobrescribas sin confirmar.
```

## Registro en el catálogo

Añade una línea a `catalog.tsv` usando TAB como separador:

```text
formatear-markdown	Normaliza la estructura de archivos Markdown	SKILL.md
```

Para una skill con apoyo:

```text
mi-skill	Descripción corta	SKILL.md,references/ejemplos.md,scripts/helper.sh
```

## Verificación local

```bash
./install.sh list
rm -rf /tmp/arggon-skills-test && mkdir -p /tmp/arggon-skills-test
cd /tmp/arggon-skills-test
/path/a/arggon-skills/install.sh install mi-skill
find .agentes -type f
```

Si la instalación remota se prueba antes del push, usa `ARGGON_SKILLS_REF` para apuntar a una rama y `ARGGON_SKILLS_CATALOG` para usar un catálogo local.

## Errores frecuentes

| Síntoma | Causa probable |
| --- | --- |
| `skill no existe en el catálogo` | Falta la línea en `catalog.tsv` o el nombre no coincide. |
| `no se pudo descargar skills/...` | El archivo no existe en la rama indicada por `ARGGON_SKILLS_REF`. |
| El agente no usa la skill | La `description` no menciona cuándo usarla. |
| Archivos de apoyo ausentes | No se listaron en la tercera columna del catálogo. |
