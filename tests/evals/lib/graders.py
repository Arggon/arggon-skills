#!/usr/bin/env python3
"""Graders SOTA: determinista + regex + tool + file + schema + LLM-judge."""
from __future__ import annotations
import json, os, re, shlex, shutil, subprocess, tempfile
from pathlib import Path

def _target_text(g, ctx):
    t = g.get("target", g.get("focus", "output"))
    if t in ("output", "last_message"):
        return ctx.get("output", "")
    if t in ("trace", "transcript"):
        return json.dumps(ctx.get("events", [])) + "\n" + ctx.get("raw", "")
    if t == "files":
        return "\n".join(ctx.get("files_created", []))
    if isinstance(t, dict) and t.get("source") == "file":
        fp = Path(ctx["workspace"]) / t.get("path", "")
        try:
            return fp.read_text(encoding="utf-8")
        except Exception:
            return ""
    if isinstance(t, str) and (t.startswith("/") or t.startswith(".")):
        fp = Path(ctx["workspace"]) / t
        try:
            return fp.read_text(encoding="utf-8")
        except Exception:
            return ""
    return ctx.get("output", "")

def _files_created(ctx):
    ws = Path(ctx["workspace"])
    created = []
    for p in ws.rglob("*"):
        if p.is_file() and ".agents" not in p.parts and ".opencode" not in p.parts and ".claude" not in p.parts and ".git" not in p.parts:
            created.append(str(p.relative_to(ws)))
    return created

def _regex_match(pattern, text, flags, match):
    fl = re.IGNORECASE if ("i" in (flags or "")) else 0
    if match == "not_contains":
        return re.search(pattern, text, fl) is None
    m = re.findall(pattern, text, fl)
    if isinstance(match, str) and match.startswith("count:"):
        return len(m) == int(match.split(":", 1)[1])
    if match == "count:N":
        return False
    return re.search(pattern, text, fl) is not None

def _run_deterministic(g, ctx):
    cmd = g.get("run") or g.get("cmd") or g.get("command")
    if not cmd:
        return False, "sin 'run'"
    out_file = Path(ctx["workspace"]) / ".eval_output.txt"
    try:
        out_file.write_text(ctx.get("output", ""), encoding="utf-8")
    except Exception:
        pass
    trace_file = Path(ctx["workspace"]) / ".eval_trace.jsonl"
    try:
        trace_file.write_text(ctx.get("raw", ""), encoding="utf-8")
    except Exception:
        pass
    env = os.environ.copy()
    env.update({
        "WORKSPACE": ctx["workspace"],
        "OUTPUT_FILE": str(out_file),
        "OUTPUT": ctx.get("output", ""),
        "TRANSCRIPT": ctx.get("raw", ""),
        "TRANSCRIPT_FILE": str(trace_file),
        "SKILL_DIR": ctx.get("skill_dir", ""),
        "TASK_DIR": ctx.get("task_dir", ""),
        "PROMPT": ctx.get("prompt", ""),
        "EVAL_OUTPUT": ctx.get("output", ""),
        "SUITE_DIR": ctx.get("suite_dir", ""),
        "SKILL_EVALS_DIR": ctx.get("suite_dir", ""),
    })
    try:
        proc = subprocess.run(cmd, shell=True, cwd=ctx["workspace"], env=env,
                              capture_output=True, text=True, timeout=g.get("timeout", 120))
    except subprocess.TimeoutExpired:
        return False, "timeout grader"
    ok = proc.returncode == 0
    ev = ((proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")).strip()
    return ok, ev or f"exit={proc.returncode}"

def _run_llm(g, ctx):
    """LLM-as-judge vía judge_cmd. PASS/FAIL/UNKNOWN; multi-judge 2/3. Ver calibración en references."""
    judge_cmd = g.get("judge_cmd") or ctx.get("judge_cmd")
    criteria = g.get("criteria") or g.get("rubric") or g.get("body") or ""
    focus = _target_text(g, ctx)
    votes_n = int(g.get("votes", 3))
    if not judge_cmd:
        return False, "LLM-judge requiere 'judge_cmd' (no verificable sin juez); usa grader determinista"
    prompt = (
        "Eres un juez estricto de evals. Aplica la rúbrica. Responde SOLO con una línea: PASS, FAIL o UNKNOWN. "
        "Si no hay evidencia suficiente, UNKNOWN. No penalices estilo/formato si la rúbrica no lo pide.\n\n"
        f"RÚBRICA:\n{criteria}\n\nTEXTO A EVALUAR:\n{focus[:12000]}"
    )
    votes = []
    for _ in range(votes_n):
        try:
            proc = subprocess.run(shlex.split(judge_cmd), input=prompt, capture_output=True, text=True, timeout=120)
            ans = (proc.stdout or "").strip().upper().split()
            votes.append(ans[0] if ans else "UNKNOWN")
        except Exception as e:
            votes.append("UNKNOWN")
    pass_votes = sum(1 for v in votes if v.startswith("PASS"))
    ok = pass_votes >= (votes_n // 2 + 1)
    return ok, f"votes={votes}"

def run_grader(g, ctx):
    gtype = (g.get("type") or "deterministic").lower()
    name = g.get("name") or g.get("id") or gtype
    weight = float(g.get("weight", 1))
    passed = False
    evidence = ""
    score = 0.0

    if gtype in ("deterministic", "script", "custom", "code"):
        passed, evidence = _run_deterministic(g, ctx); score = 1.0 if passed else 0.0
    elif gtype == "regex":
        text = _target_text(g, ctx)
        passed = _regex_match(g.get("pattern", ""), text, g.get("flags"), g.get("match", "contains"))
        evidence = f"regex match={g.get('match','contains')}"; score = 1.0 if passed else 0.0
    elif gtype == "tool_used":
        tool = g.get("tool", "")
        min_n = int(g.get("min", 1)); max_n = g.get("max", None)
        im = g.get("input_match")
        n = 0
        for c in ctx.get("tool_calls", []):
            if (c.get("tool", "").lower() == tool.lower()):
                if im:
                    if re.search(im, json.dumps(c.get("input", {}))):
                        n += 1
                else:
                    n += 1
        passed = n >= min_n and (max_n is None or n <= int(max_n))
        evidence = f"calls={n} min={min_n} max={max_n}"; score = 1.0 if passed else 0.0
    elif gtype == "tool_order":
        seq = [c.get("tool", "").lower() for c in ctx.get("tool_calls", [])]
        before = (g.get("before") or {})
        after = (g.get("after") or {})
        btool = (before.get("tool") if isinstance(before, dict) else before or "").lower()
        atool = (after.get("tool") if isinstance(after, dict) else after or "").lower()
        bi = next((i for i, t in enumerate(seq) if t == btool), None)
        ai = next((i for i, t in enumerate(seq) if t == atool), None)
        passed = bi is not None and ai is not None and bi < ai
        evidence = f"order {btool}@{bi} < {atool}@{ai}"; score = 1.0 if passed else 0.0
    elif gtype == "file_exists":
        pattern = g.get("path", "*")
        exists = g.get("exists", True)
        ws = Path(ctx["workspace"])
        found = [str(p.relative_to(ws)) for p in ws.rglob("*") if p.is_file() and Path(str(p.relative_to(ws))).match(pattern)]
        # also try glob at top
        if not found:
            found = [str(p) for p in ws.glob(pattern)]
        passed = bool(found) == bool(exists)
        evidence = f"found={found[:5]}"; score = 1.0 if passed else 0.0
    elif gtype == "schema":
        try:
            data = json.loads(_target_text(g, ctx))
            required = (json.load(open(Path(ctx.get("task_dir","")) / g.get("schema",""))).get("required", []) if g.get("schema") else g.get("required", []))
            passed = isinstance(data, dict) and all(k in data for k in required)
        except Exception as e:
            passed = False; evidence = f"schema err {e}"
        score = 1.0 if passed else 0.0
    elif gtype in ("llm", "model", "rubric", "llm_rubric"):
        passed, evidence = _run_llm(g, ctx); score = 1.0 if passed else 0.0
    elif gtype == "baseline":
        # LLM-judge vs referencia (transcript/output) al menos igual de bien; requiere judge_cmd. (Anthropic `baseline`.)
        bf = Path(ctx.get("task_dir", "")) / (g.get("baseline_file") or g.get("baseline") or "")
        ref = ""
        if bf.exists():
            try:
                ref = bf.read_text(encoding="utf-8")
            except Exception:
                ref = ""
        crit = (g.get("criteria", "") + "\n\nREFERENCIA (baseline, no peor):\n" + ref).strip()
        passed, evidence = _run_llm({**g, "criteria": crit}, ctx); score = 1.0 if passed else 0.0
    elif gtype in ("unknown",):
        passed = False; evidence = "UNKNOWN"; score = 0.0
    else:
        passed = False; evidence = f"grader type no soportado: {gtype}"; score = 0.0

    return {"name": name, "type": gtype, "passed": bool(passed), "score": score,
            "weight": weight, "evidence": evidence[:2000], "text": g.get("text") or g.get("criteria") or name}

def run_graders(graders, ctx):
    results = [run_grader(g, ctx) for g in graders]
    total_w = sum(r["weight"] for r in results) or 1.0
    score = sum(r["score"] * r["weight"] for r in results) / total_w
    passed_count = sum(1 for r in results if r["passed"])
    return results, score, passed_count, len(results)
