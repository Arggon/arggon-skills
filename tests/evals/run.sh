#!/usr/bin/env bash
# Arnés SOTA de evals de skills. Ejemplo:
#   tests/evals/run.sh --skill skills/git-commit --agent opencode --trials 5 --mode all
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$HERE/skill-evals.py" "$@"
