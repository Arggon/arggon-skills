# Arnés de evals reproducible (SOTA)

## Estructura
evals/ por skill; evals.json; trigger_evals.json; tasks/<caso>/{instruction.md,fixture.sh,fixtures,oracle,tests,graders}; results/ gitignored; no shipped salvo catalog. Harbor task.md+verifier/+oracle/; skillgrade eval.yaml+task.toml+…; skill-creator <skill>-workspace/iteration-N.

## Flujo
define success → static → draft → manual trigger → tasks → paired trials aislados N → capture trace+artifacts+tokens+cost+time → draft assertions while running → grade (det+LLM+human) → grading.json → aggregate benchmark.json → analyst + transcripts + human → improve task/grader before skill → iterate → trigger optimize → CI → monitoring.

## Aislamiento / reproducibilidad
- tmp por trial; reset; no shared state; no git history previo; no artifacts previos.
- container; stable env; same eval for method+baseline; harness≈production.
- paired arms same task/container/config.
- seeds/ordering; retries (infra≠agent); timeouts; turn caps; cost caps; max_cost_usd; no API key leakage; trust/sandbox; least privilege; tool granting; mocks; scaffolds; history; add_dirs; mock MCP + replay; no partial state leakage.

## Instalación de la skill en trial (agent-agnóstico)
OpenCode .agents/skills/<id>, .opencode/skills, .claude/skills, global; Claude .claude/skills,~/.claude/skills; Gemini .agents/skills; estándar agentskills.io; arggon-skills instala en .agentes/skills (añade config/symlink si tu agente no lo descubre). Para trials, copia la skill a .agents/skills/<name> en tmp excluyendo evals/.

## Headless
OpenCode opencode run --format json --auto [--archived] [--standalone] [--model p/m] [--agent]; Claude claude -p --output-format stream-json --verbose [--include-partial-messages] [--output-schema] [--model]; Codex codex exec --json [--sandbox workspace-write] [--output-schema]. No interactivo; permisos least privilege; sandbox; sin secretos.

## Captura
JSONL traza; tool calls; order; commands+exit; skill invoked; final message; artifacts; tokens in/out/reasoning/cache; cost; wall time; timestamps; sessionID; save immediately.

## Graders wiring
det cmd exit0; env WORKSPACE/OUTPUT_FILE/TRANSCRIPT/SKILL_DIR; regex; tool; file; schema; LLM criteria+schema+UNKNOWN+juez≠eval+2/3+calibrado; baseline reference .jsonl; custom.

## Agregación
grading.json,timing.json,benchmark.json,comparison.json,analysis.json,history.json; mean±stddev;Δ;CI;pass@k/pass^k;flip;cost;time;n;notes.

## CI
PR skills/**; static; trigger; paired; threshold; --fail-under/--ci; results artifact; cost; no secrets; cache; --smoke; reproducible; regression; eval-driven. (Anthropic CI; NVIDIA advanced-ci; skillgrade; skilldx; claude plugin eval.)

## Seguridad
trust; sandbox; no untrusted-as-instructions; least privilege; no secrets; scanning.