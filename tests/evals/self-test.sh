#!/usr/bin/env bash
# Self-test del arnés sin modelo: compila, valida schemas, corre mock + graders sobre oracle.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
EVALS="$ROOT/tests/evals"
SUITE="$ROOT/skills/git-commit/evals"

python3 -m py_compile "$EVALS/skill-evals.py" "$EVALS"/lib/*.py "$SUITE"/graders/*.py
python3 - <<PY
import json
json.load(open("$SUITE/evals.json"))
json.load(open("$SUITE/trigger_evals.json"))
print("schemas OK")
PY

TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

# graders sobre oracle (referencia debe pasar)
for d in feat-simple fix-bug docs-only refactor breaking-change no-commit; do
  case "$d" in
    feat-simple) t=feat;; fix-bug) t=fix;; docs-only) t=docs;; refactor) t=refactor;; breaking-change) t=feat;; no-commit) t=feat;;
  esac
  extra=""; [ "$d" = breaking-change ] && extra=" breaking"
  cp "$SUITE/tasks/$d/oracle.txt" "$TMP/oracle"
  OUTPUT_FILE="$TMP/oracle" python3 "$SUITE/graders/conventional_commit.py" "$t" $extra >/dev/null
done
echo "graders vs oracle OK"

# arnés con agente mock (no mide calidad; verifica mecánica)
python3 "$EVALS/skill-evals.py" --skill "$ROOT/skills/git-commit" --suite "$SUITE"   --agent mock --trials 2 --mode trigger --mock-output 'feat: x' --out "$TMP/trig" >/dev/null
python3 "$EVALS/skill-evals.py" --skill "$ROOT/skills/git-commit" --suite "$SUITE"   --agent mock --trials 2 --mode tasks --baseline without --mock-output 'feat: x' --out "$TMP/tasks" >/dev/null
test -f "$TMP/tasks/benchmark.json"
test -f "$TMP/trig/trigger_benchmark.json"
echo "harness mock OK"
echo "evals self-test OK"
