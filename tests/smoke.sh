#!/usr/bin/env bash
# Pruebas rápidas del instalador usando el checkout local.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

bash "$ROOT/install.sh" list >/dev/null

bash "$ROOT/install.sh" install hello-world -d "$TMP/skills"
test -f "$TMP/skills/hello-world/SKILL.md"

HOME="$TMP/home" bash "$ROOT/install.sh" install skill-creator --global
test -f "$TMP/home/.agentes/skills/skill-creator/references/authoring.md"

bash "$ROOT/install.sh" install arggon-research -d "$TMP/skills"
test -f "$TMP/skills/arggon-research/SKILL.md"
test -f "$TMP/skills/arggon-research/references/metodo-cientifico.md"
test -f "$TMP/skills/arggon-research/references/revision-sota.md"
test -f "$TMP/skills/arggon-research/references/rigor-experimental.md"
test -f "$TMP/skills/arggon-research/references/plantilla-informe.md"

if bash "$ROOT/install.sh" install hello-world -d "$TMP/skills" 2>/dev/null; then
  echo "falló: se permitió sobrescribir sin --force" >&2
  exit 1
fi
bash "$ROOT/install.sh" install hello-world -d "$TMP/skills" --force

bash "$ROOT/install.sh" remove hello-world -d "$TMP/skills"
test ! -e "$TMP/skills/hello-world"

echo "smoke tests OK"
