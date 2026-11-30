# Plantillas

## evals.json
```json
{"skill_name":"mi-skill","evals":[
 {"id":1,"name":"caso-descriptivo","prompt":"...","expected_output":"...","files":[],
  "fixture":"tasks/caso/fixture.sh","baseline":true,
  "graders":[
   {"type":"deterministic","run":"tasks/caso/tests/check.sh","weight":1},
   {"type":"regex","pattern":"...","target":"output","match":"contains","weight":1},
   {"type":"tool_used","tool":"Skill","input_match":"mi-skill","min":1},
   {"type":"file_exists","path":"...","exists":true},
   {"type":"llm","criteria":"PASS si... FAIL si... UNKNOWN si...","focus":"output","weight":1}]}
]}
```

## trigger_evals.json
```json
{"skill_name":"mi-skill","cases":[
 {"id":1,"query":"...","should_trigger":true},
 {"id":2,"query":"...","should_trigger":false,"near_miss":true}]}
```

## grading.json
```json
{"expectations":[{"text":"...","passed":true,"evidence":"..."}],
 "summary":{"passed":1,"failed":0,"total":1,"pass_rate":1.0},
 "execution_metrics":{"tool_calls":{},"total_tool_calls":0,"total_steps":1,"errors_encountered":0,"output_chars":0,"transcript_chars":0},
 "timing":{"executor_duration_seconds":0,"grader_duration_seconds":0,"total_duration_seconds":0},
 "claims":[],"user_notes_summary":{"uncertainties":[],"needs_review":[],"workarounds":[]},"eval_feedback":{"suggestions":[],"overall":""}}
```

## benchmark.json
```json
{"metadata":{"skill_name":"...","executor_model":"...","analyzer_model":"...","timestamp":"...","evals_run":[],"runs_per_configuration":5,"harness":"...","agent_version":"..."},
 "runs":[{"eval_id":1,"eval_name":"...","configuration":"with_skill","run_number":1,
   "result":{"pass_rate":1.0,"passed":1,"failed":0,"total":1,"time_seconds":0,"tokens":0,"tool_calls":0,"errors":0},"expectations":[],"notes":[]}],
 "run_summary":{"with_skill":{"pass_rate":{"mean":0,"stddev":0,"min":0,"max":0}},"without_skill":{"pass_rate":{"mean":0,"stddev":0,"min":0,"max":0}},"delta":{"pass_rate":"+0.00","time_seconds":"+0.0","tokens":"+0"}},
 "notes":[]}
```

## Checklist SOTA
- [ ] Éxito definido antes; outcome/process/style/efficiency + triggering + safety.
- [ ] SKILL.md válido; description; conciso; ejemplos; done; MCRI; multi-model.
- [ ] Golden set balanceado; realista; oracle; no leakage; holdout; no low-signal.
- [ ] Trigger evals + near-miss + routing.
- [ ] Determinista primero; LLM calibrado; humano; no formatting-only; UNKNOWN; no hack.
- [ ] Paired with/without; ablaciones; aislamiento; contenedor; seeds.
- [ ] ≥5 trials; mean±stddev; SEM; 95%CI; paired; pass@k/pass^k; flip; corrección; n.
- [ ] Traces; grading; benchmark; versionado; no inventar.
- [ ] Analyst + transcripts + humano; fix eval before skill.
- [ ] Capability→regression; saturation; CI; hygiene; monitoring; safety.