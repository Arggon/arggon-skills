# arggon-skills

Colección de **skills independientes para agentes de IA**. Cada skill es una carpeta autocontenida con un `SKILL.md` (y archivos de apoyo opcionales) que se instala con un solo comando.

## Instalación rápida

Instala una skill en la carpeta `.agentes/` del **proyecto actual** (comportamiento por defecto):

```bash
curl -fsSL https://raw.githubusercontent.com/Arggon/arggon-skills/main/install.sh \
  | bash -s -- install hello-world
```

Para instalarla a **nivel de usuario del sistema operativo** (`~/.agentes/`), añade la flag `--global`:

```bash
curl -fsSL https://raw.githubusercontent.com/Arggon/arggon-skills/main/install.sh \
  | bash -s -- install hello-world --global
```

## Instalador local

Si ya clonaste este repositorio, usa el instalador directamente. En ese caso el instalador lee el catálogo y los archivos del checkout local, así que puedes probar una skill antes de hacer push:

```bash
./install.sh list
./install.sh install <skill>              # -> ./.agentes/skills/<skill>/
./install.sh install <skill> --global     # -> ~/.agentes/skills/<skill>/
./install.sh remove <skill> [--global]
```

### Flags

| Flag | Efecto |
| --- | --- |
| `-p`, `--project` | Instala en `./.agentes/skills/` (por defecto). |
| `-g`, `--global` | Instala en `~/.agentes/skills/` (nivel de usuario del OS). |
| `-d`, `--dir RUTA` | Instala en una ruta personalizada. |
| `-f`, `--force` | Sobrescribe una skill ya instalada. |

Si se pasan varias flags de ámbito, la última gana. `--dir` tiene prioridad sobre todas.

### Variables de entorno

| Variable | Descripción |
| --- | --- |
| `ARGGON_SKILLS_REF` | Rama o tag a instalar (por defecto: `main`). |
| `ARGGON_SKILLS_CATALOG` | Ruta local al catálogo `.tsv` (para desarrollo y pruebas). |

## Estructura resultante

```text
proyecto/
└── .agentes/
    └── skills/
        └── <skill>/
            ├── SKILL.md
            └── ... archivos de apoyo
```

Con `--global` la raíz es `~/.agentes/skills/` en lugar de `./.agentes/skills/`.

## Skills incluidas

| Skill | Descripción |
| --- | --- |
| `hello-world` | Plantilla mínima que muestra el formato de una skill. |
| `git-commit` | Ayuda a escribir mensajes de commit convencionales. |
| `skill-creator` | Guía para crear y publicar nuevas skills en este repositorio. |
| `arggon-research` | Investigación rigurosa: método científico, revisiones SOTA y estándares de reproducibilidad. |
| `eval-creator` | Crea evals de agent skills a nivel SOTA: triggering, graders, LLM-as-judge calibrado, eval pareada con/sin skill, métricas, estadística, arnés reproducible y CI. |

## Añadir una skill

1. Crea `skills/<nombre>/SKILL.md` con frontmatter `name` y `description`.
2. Si necesitas archivos de apoyo, guárdalos dentro de esa carpeta (por ejemplo `references/`).
3. Añade una línea a `catalog.tsv` con: nombre, descripción y la lista de archivos separados por comas.
4. Comprueba con `./install.sh list` y con una instalación local en un directorio temporal.
5. Haz commit y push a `main`: el instalador empieza a servir la skill desde `raw.githubusercontent.com`.

La guía completa está en la skill `skill-creator` (`skills/skill-creator/references/authoring.md`).

## Evals de skills (arnés SOTA)

Además de validar el instalador (`tests/smoke.sh`), el repo incluye un arnés agent-agnóstico para **evals de skills** en `tests/evals/` (ver `tests/evals/README.md` y la skill `eval-creator`):

```bash
# eval pareada con/sin skill, N trials aislados, graders + triggering
tests/evals/run.sh --skill skills/git-commit --agent opencode --trials 5 --mode all --baseline without
# self-test sin modelo
tests/evals/self-test.sh
```

Piloto completo para `git-commit` en `skills/git-commit/evals/`. Los `evals/` **no se instalan** (no se listan en `catalog.tsv`). CI: `.github/workflows/skill-evals.yml`. No se inventan resultados; los artefactos quedan en `results/`.

## Licencia

MIT — ver [LICENSE](LICENSE).
