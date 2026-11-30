# Graders y calibración LLM-as-judge

## Jerarquía
Determinista > LLM-judge calibrado > humano. Combina. Scoring weighted / binary / hybrid.

## Graders deterministas
- string exact/regex/fuzzy; fail-to-pass / pass-to-pass; build/test; lint/type/security; outcome verification; state checks (FS/DB/backend); artifact; schema JSON; tool_used (used; params; min/max; incl min:0,max:0 must-not); tool_order; turns/tokens; file_exists glob; regex traza/archivo (contains/not_contains/count:N; flags; no inline (?i)); mock expect; no test that compares value to itself; no silence error; no grade only path.
- Rápido/barato/objetivo/reproducible/debuggable; brittle a variación válida. claude plugin eval no custom-code graders; comunidad sí.

## LLM-as-judge (cuándo + cómo SOTA)
Usa cuando no hay verifier y hay nuance/open-ended/style/completeness/groundedness. No si hay test determinista (SkillsBench).
- Calibrar con humanos expertos; kappa; accuracy vs human; inter-annotator; recalibrar; evaluation drift.
- Rúbrica clara estructurada por dimensión; PASS/FAIL concreto; UNKNOWN escape; criteria; JSON schema; retries formato; un juez aislado por dimensión; reference-based; few-shot anchors; no grade formatting-only.
- Bias (MT-Bench): position; verbosity; self-enhancement; reasoning. Mitiga: swap order; pairwise blind; juez≠evaluado; juez fuerte; no penalizar estilo; suspect judge before plugin.
- Multi-judge consensus; claude plugin eval 3 votes PASS≥2; majority.
- 2026 calibration: ordinal (Quantiles, Not Points); post-hoc anchor mapping; linear probes uncertainty; calibrated inference + bias correction (evalstats).
- Groundedness/coverage/source-quality; research agents.
- Blind comparator + analyzer (winner/loser; instruction_following; suggestions; comparison.json/analysis.json).
- Human judicioso; spot-check; systematic; calibration; periodic; occasional.

## Analyst / meta-evals
Non-discriminating; always-pass; flaky; high-variance; grader bugs; eval_feedback; anti-hack/bypass; Δ negativo + Skill ok ⇒ suspect juez; saturation; read transcripts; fix eval before tuning skill; reference solution passes; --validate.

## grading.json
{expectations:[{text,passed,evidence}],summary{passed,failed,total,pass_rate},execution_metrics,timing,claims,user_notes_summary,eval_feedback}. evidence obligatorio.