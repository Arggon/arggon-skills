#!/usr/bin/env bash
# arggon-skills: instalador de skills independientes para agentes de IA.
# Uso rápido (curl | bash):
#   curl -fsSL https://raw.githubusercontent.com/Arggon/arggon-skills/main/install.sh \
#     | bash -s -- install <skill> [--global]
set -euo pipefail

REPO="Arggon/arggon-skills"
REF="${ARGGON_SKILLS_REF:-main}"
RAW="https://raw.githubusercontent.com/$REPO/$REF"
CATALOG="${ARGGON_SKILLS_CATALOG:-}"
LOCAL_CATALOG=""

# Si se ejecuta desde un checkout local, usar su catálogo (útil para desarrollo).
case "$0" in
  */*) [ -f "$(dirname "$0")/catalog.tsv" ] && LOCAL_CATALOG="$(dirname "$0")/catalog.tsv" ;;
esac

# Si el catálogo es local, los archivos también se leen del checkout local.
SKILLS_ROOT=""
if [ -n "$CATALOG" ]; then
  SKILLS_ROOT="$(dirname "$CATALOG")"
elif [ -n "$LOCAL_CATALOG" ]; then
  SKILLS_ROOT="$(dirname "$LOCAL_CATALOG")"
fi
[ -d "$SKILLS_ROOT/skills" ] || SKILLS_ROOT=""

die() { printf 'arggon-skills: error: %s\n' "$*" >&2; exit 1; }
info() { printf 'arggon-skills: %s\n' "$*"; }

fetch_file() {
  local rel="$1" out="$2"
  mkdir -p "$(dirname "$out")"
  if [ -n "$SKILLS_ROOT" ]; then
    cp "$SKILLS_ROOT/$rel" "$out"
  else
    curl -fsSL "$RAW/$rel" -o "$out"
  fi
}

usage() {
  cat <<'USAGE'
arggon-skills — instala skills independientes para agentes de IA

Uso:
  arggon-skills install <skill> [opciones]
  arggon-skills list
  arggon-skills remove <skill> [opciones]
  arggon-skills help

Opciones de install / remove:
  -p, --project      Instalar en ./.agentes/skills/  (por defecto)
  -g, --global       Instalar en ~/.agentes/skills/  (nivel de usuario del OS)
  -d, --dir RUTA     Instalar en una ruta personalizada
  -f, --force        Sobrescribir una skill ya instalada

Variables de entorno:
  ARGGON_SKILLS_REF      Rama o tag a instalar (por defecto: main)
  ARGGON_SKILLS_CATALOG  Ruta local al catálogo (para desarrollo y pruebas)

Ejemplos:
  arggon-skills install hello-world
  arggon-skills install git-commit --global
  curl -fsSL https://raw.githubusercontent.com/Arggon/arggon-skills/main/install.sh | bash -s -- install hello-world --global
USAGE
}

read_catalog() {
  if [ -n "$CATALOG" ]; then
    cat "$CATALOG"
  elif [ -n "$LOCAL_CATALOG" ]; then
    cat "$LOCAL_CATALOG"
  else
    curl -fsSL "$RAW/catalog.tsv" || die "no se pudo descargar el catálogo desde $RAW/catalog.tsv"
  fi
}

CATALOG_DATA=""
catalog() {
  [ -n "$CATALOG_DATA" ] || CATALOG_DATA="$(read_catalog)"
  printf '%s\n' "$CATALOG_DATA"
}

find_skill() {
  printf '%s\n' "$CATALOG_DATA" | awk -F '\t' -v n="$1" '
    /^[[:space:]]*#/ { next }
    NF >= 3 && $1 == n { print; found=1; exit }
    END { exit found ? 0 : 1 }
  '
}

cmd_list() {
  catalog >/dev/null
  printf '%-22s %s\n' "SKILL" "DESCRIPCION"
  printf '%-22s %s\n' "-----" "------------"
  printf '%s\n' "$CATALOG_DATA" | awk -F '\t' '
    /^[[:space:]]*#/ { next }
    NF >= 2 { printf "%-22s %s\n", $1, $2 }
  '
  printf '\nUsa: arggon-skills install <skill> [--global]\n'
}

resolve_dir() {
  local global="$1" dir="$2"
  if [ -n "$dir" ]; then
    printf '%s\n' "$dir"
  elif [ "$global" -eq 1 ]; then
    printf '%s\n' "$HOME/.agentes/skills"
  else
    printf '%s\n' "$PWD/.agentes/skills"
  fi
}

cmd_install() {
  local name="" global=0 dir="" force=0
  while [ "$#" -gt 0 ]; do
    case "$1" in
      -g|--global|--user) global=1; shift ;;
      -p|--project) global=0; shift ;;
      -d|--dir) [ "$#" -ge 2 ] || die "--dir requiere una ruta"; dir="$2"; shift 2 ;;
      -f|--force) force=1; shift ;;
      -h|--help) usage; return 0 ;;
      --) shift; break ;;
      -*) die "opción desconocida: $1" ;;
      *) [ -z "$name" ] || die "demasiados argumentos: $1"; name="$1"; shift ;;
    esac
  done
  [ -n "$name" ] || die "falta el nombre de la skill (usa 'list' para ver las disponibles)"

  catalog >/dev/null
  local line
  line="$(find_skill "$name")" || die "skill '$name' no existe en el catálogo"
  local files_csv
  files_csv="$(printf '%s\n' "$line" | cut -f3)"

  local target dest
  target="$(resolve_dir "$global" "$dir")"
  dest="$target/$name"

  if [ -e "$dest" ]; then
    if [ "$force" -eq 1 ]; then
      rm -rf "$dest"
    else
      die "'$dest' ya existe. Usa --force para sobrescribir."
    fi
  fi

  mkdir -p "$dest"
  local file n=0
  IFS=',' read -r -a file_list <<< "$files_csv"
  for file in "${file_list[@]}"; do
    [ -n "$file" ] || continue
    # Validación básica: solo rutas relativas y sin segmentos '..'.
    case "$file" in
      /*|*..*|*\\*) die "ruta inválida en el catálogo: $file" ;;
    esac
    fetch_file "skills/$name/$file" "$dest/$file" \
      || die "no se pudo obtener skills/$name/$file"
    n=$((n + 1))
  done

  info "skill '$name' instalada en $dest ($n archivo(s))"
}

cmd_remove() {
  local name="" global=0 dir=""
  while [ "$#" -gt 0 ]; do
    case "$1" in
      -g|--global|--user) global=1; shift ;;
      -p|--project) global=0; shift ;;
      -d|--dir) [ "$#" -ge 2 ] || die "--dir requiere una ruta"; dir="$2"; shift 2 ;;
      -h|--help) usage; return 0 ;;
      --) shift; break ;;
      -*) die "opción desconocida: $1" ;;
      *) [ -z "$name" ] || die "demasiados argumentos: $1"; name="$1"; shift ;;
    esac
  done
  [ -n "$name" ] || die "falta el nombre de la skill"

  local target dest
  target="$(resolve_dir "$global" "$dir")"
  dest="$target/$name"
  [ -e "$dest" ] || die "'$dest' no existe"
  rm -rf "$dest"
  info "skill '$name' eliminada de $dest"
}

main() {
  [ "$#" -ge 1 ] || { usage; exit 1; }
  local cmd="$1"; shift
  case "$cmd" in
    install|add) cmd_install "$@" ;;
    list|ls) cmd_list "$@" ;;
    remove|uninstall|rm) cmd_remove "$@" ;;
    help|-h|--help) usage ;;
    *) die "comando desconocido: $cmd (usa 'help')" ;;
  esac
}

main "$@"
