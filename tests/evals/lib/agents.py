#!/usr/bin/env python3
"""Adaptadores de agente headless (agent-agnóstico)."""
from __future__ import annotations
import json, os, shutil, subprocess, time, shlex
from pathlib import Path

SKILL_DIR_NAMES = [".agents/skills", ".opencode/skills", ".claude/skills"]

def read_skill_name(skill_dir: str) -> str:
    p = Path(skill_dir) / "SKILL.md"
    name = Path(skill_dir).name
    if p.exists():
        try:
            text = p.read_text(encoding="utf-8")
        except Exception:
            return name
        if text.startswith("---"):
            end = text.find("---", 3)
            fm = text[3:end if end != -1 else len(text)]
            for line in fm.splitlines():
                line = line.strip()
                if line.startswith("name:"):
                    v = line.split(":", 1)[1].strip().strip('"').strip("'")
                    if v:
                        return v
        return name
    return name

def install_skill(skill_src: str, workspace: str, skill_id: str, target_rel: str = ".agents/skills") -> str:
    """Copia la skill (excluyendo evals/ y results/) a workspace/target_rel/skill_id."""
    dst = Path(workspace) / target_rel / skill_id
    if dst.exists():
        shutil.rmtree(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    src = Path(skill_src)
    def ignore(dir, names):
        return [n for n in names if n in {"evals", "results", ".git", "__pycache__", "node_modules"}]
    shutil.copytree(src, dst, ignore=ignore)
    return str(dst)

def _walk(obj, fn):
    if isinstance(obj, dict):
        fn(obj)
        for v in obj.values():
            _walk(v, fn)
    elif isinstance(obj, list):
        for v in obj:
            _walk(v, fn)

def parse_jsonl_events(raw: str):
    events = []
    for line in raw.splitlines():
        line = line.strip()
        if not line or not (line.startswith("{") or line.startswith("[")):
            continue
        try:
            events.append(json.loads(line))
        except Exception:
            pass
    return events

def extract_tool_calls(events):
    calls = []
    def fn(o):
        tool = o.get("tool") or o.get("name") or o.get("tool_name")
        if isinstance(tool, str) and tool and any(k in o for k in ("input", "state", "arguments", "args", "parameters", "params")):
            inp = o.get("input") or (o.get("state") or {}).get("input") or o.get("arguments") or o.get("args") or o.get("parameters") or o.get("params") or {}
            calls.append({"tool": tool, "input": inp})
    for e in events:
        _walk(e, fn)
    return calls

def extract_text(events, raw: str) -> str:
    texts = []
    def fn(o):
        if o.get("type") in ("text", "agent_message", "message") or "text" in o and isinstance(o.get("text"), str):
            t = o.get("text")
            if isinstance(t, str) and t.strip():
                texts.append(t)
    for e in events:
        _walk(e, fn)
    if texts:
        return texts[-1]
    # fallback: strip non-json lines
    plain = [l for l in raw.splitlines() if l.strip() and not l.strip().startswith("{")]
    return "\n".join(plain).strip()

def skill_invoked(events, raw: str, skill_id: str) -> bool:
    needle = skill_id.lower()
    blob = json.dumps(events).lower() + "\n" + raw.lower()
    # explicit tool call
    for c in extract_tool_calls(events):
        t = (c.get("tool") or "").lower()
        inp = json.dumps(c.get("input") or {}).lower()
        if t in ("skill",) and (needle in inp or needle in t):
            return True
    # heuristics
    markers = [f'skill_content name="{needle}"', f'"id": "{needle}"', f'"skill": "{needle}"',
               f'"name": "{needle}"', f"skill {needle}", f"skills/{needle}/", f"/{needle}/skill.md"]
    return any(m in blob for m in markers)

def extract_tokens(events):
    tot = {"input": 0, "output": 0, "reasoning": 0, "cache_read": 0, "cache_write": 0, "cost": 0.0}
    def fn(o):
        toks = o.get("tokens") or o.get("usage")
        if isinstance(toks, dict):
            tot["input"] += int(toks.get("input", toks.get("input_tokens", toks.get("prompt_tokens", 0))) or 0)
            tot["output"] += int(toks.get("output", toks.get("output_tokens", toks.get("completion_tokens", 0))) or 0)
            tot["reasoning"] += int(toks.get("reasoning", toks.get("reasoning_tokens", 0)) or 0)
            cache = toks.get("cache") or {}
            if isinstance(cache, dict):
                tot["cache_read"] += int(cache.get("read", 0) or 0)
                tot["cache_write"] += int(cache.get("write", 0) or 0)
            tot["cache_read"] += int(toks.get("cache_read_input_tokens", toks.get("cache_read", 0)) or 0)
            tot["cache_write"] += int(toks.get("cache_creation_input_tokens", toks.get("cache_write", 0)) or 0)
        if isinstance(o.get("cost"), (int, float)):
            tot["cost"] += float(o["cost"])
    for e in events:
        _walk(e, fn)
    return tot

def run_agent(*, agent: str, workspace: str, prompt: str, skill_src=None, skill_id=None,
              with_skill: bool = True, model=None, agent_name=None, timeout: int = 300,
              agent_cmd=None, standalone: bool = False, auto: bool = True,
              skill_target: str = ".agents/skills", extra_env=None, trace_path=None,
              mock_output=None, mock_skill_trigger=None):
    """Ejecuta un agente headless en workspace aislado. Devuelve dict normalizado."""
    env = os.environ.copy()
    if extra_env:
        env.update(extra_env)
    installed_skill_dir = None
    if with_skill and skill_src and skill_id:
        installed_skill_dir = install_skill(skill_src, workspace, skill_id, skill_target)

    started = time.time()
    raw = ""
    stderr = ""
    exit_code = 0
    error = None
    out_path = Path(trace_path) if trace_path else None

    def save(text):
        if out_path:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(text, encoding="utf-8")

    if agent == "mock":
        trigger = bool(mock_skill_trigger) if mock_skill_trigger is not None else with_skill
        ev = []
        if trigger and skill_id:
            ev.append({"type": "tool_use", "part": {"type": "tool", "tool": "skill", "state": {"input": {"id": skill_id}, "status": "completed"}}})
        ev.append({"type": "text", "part": {"type": "text", "text": mock_output or ""}})
        ev.append({"type": "step_finish", "part": {"type": "step-finish", "tokens": {"input": 0, "output": 0, "reasoning": 0, "cache": {"read": 0, "write": 0}}, "cost": 0.0}})
        raw = "\n".join(json.dumps(e) for e in ev)
        save(raw)
    else:
        if agent == "opencode":
            cmd = ["opencode", "run", "--format", "json", "--archived", prompt]
            if auto: cmd.insert(len(cmd) - 1, "--auto")
            if standalone: cmd.insert(len(cmd) - 1, "--standalone")
            if model: cmd += ["--model", model]
            if agent_name: cmd += ["--agent", agent_name]
        elif agent == "claude":
            cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose", "--include-partial-messages"]
            if auto: cmd += ["--permission-mode", "bypassPermissions"]
            if model: cmd += ["--model", model]
        elif agent == "codex":
            cmd = ["codex", "exec", "--json", prompt]
            if auto: cmd += ["--sandbox", "workspace-write", "--full-auto"]
            if model: cmd += ["--model", model]
        elif agent == "command":
            base = shlex.split(agent_cmd or "")
            cmd = base + [prompt]
        else:
            raise ValueError(f"agente no soportado: {agent}")

        try:
            proc = subprocess.run(cmd, cwd=workspace, env=env, capture_output=True, text=True,
                                  timeout=timeout, stdin=subprocess.DEVNULL)
            raw = proc.stdout or ""
            stderr = proc.stderr or ""
            exit_code = proc.returncode
        except subprocess.TimeoutExpired as e:
            raw = (e.stdout or "") if isinstance(e.stdout, str) else ""
            stderr = (e.stderr or "") if isinstance(e.stderr, str) else ""
            exit_code = 124
            error = f"timeout {timeout}s"
        except FileNotFoundError as e:
            error = f"agente no encontrado: {e}"
            exit_code = 127
        save(raw)

    wall = time.time() - started
    events = parse_jsonl_events(raw)
    output = extract_text(events, raw)
    tokens = extract_tokens(events)
    sid = bool(skill_id) and skill_invoked(events, raw, skill_id or "")
    return {
        "agent": agent, "model": model, "workspace": workspace,
        "installed_skill_dir": installed_skill_dir, "skill_invoked": sid,
        "output": output, "events": events, "raw": raw, "stderr": stderr[-4000:],
        "exit_code": exit_code, "error": error, "wall_seconds": round(wall, 3),
        "tokens": tokens, "tool_calls": extract_tool_calls(events),
        "trace_path": str(out_path) if out_path else None,
    }
