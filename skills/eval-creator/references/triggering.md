# Trigger evals / routing (separar de outcome)

## Por qué
Modelo solo ve name+description; triggering puede fallar aunque la skill sea perfecta. Dos mitades: ¿se carga? ¿se sigue? Vaga description ⇒ no carga o carga mal. Descriptions compiten con N skills. Undertriggering común ⇒ "pushy".

## Casos
- explicit: nombra la skill.
- implicit: escenario sin nombrarla.
- contextual: ruido realista.
- negative control (should_trigger=false): adjacent request.
- near-miss.
Balance; no one-sided (Anthropic web-search).

## Métricas
- confusion matrix should×triggered.
- precision TP/(TP+FP); recall TP/(TP+FN); F1; false-fire; undertrigger; overtrigger.
- routing table per skill; routing collisions; N competing (14→28 tested; Claude up to 100+).
- skill invocation rate + CI.
- No contar "skill invoked" como éxito en baseline sin skill; claude plugin eval excluye esos graders (scored:false); arm:both para must-not; arm:with-only.
- trials; CIs.

## Detección (OpenCode/Anthropic/OpenAI/Codex)
- OpenCode JSONL: tool:"skill", state.input.id==<id>.
- Claude: tool_used Skill, input_match namespaced plugin:skill; stream events; --include-partial-messages.
- Codex JSONL item.completed.
- detection temprana vs tardía.

## Optimizar description
train/test split; repetir; failed-to-trigger + false-triggers; history; "no repeat attempts"; improve_description; run_loop.py; iteraciones; "pushy"; trigger_words; no vago; no 1ª/2ª persona; keywords; when-to-use; no overloaded. Caveat verificado: recall 0% si ya instalada / parallel workers (issue) — aísla trials; polución registry (issue).

## trigger_evals.json
{"skill_name":"...","cases":[{"id":1,"query":"...","should_trigger":true,"near_miss":false}]}