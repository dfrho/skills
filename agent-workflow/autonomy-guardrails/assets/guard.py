#!/usr/bin/env python3
"""autonomy-guardrails PreToolUse guard.

Blocks never-do actions deterministically, so safety doesn't depend on the
model remembering a rule. Exit code 2 blocks the tool call and shows the
message to Claude; exit 0 allows it. Config: .claude/guardrails/config.json
"""
import fnmatch
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR", ".")).resolve()
try:
    CFG = json.loads((ROOT / ".claude/guardrails/config.json").read_text())
except Exception as exc:  # fail closed on a broken config
    print(f"autonomy-guardrails: config unreadable ({exc}); fix .claude/guardrails/config.json", file=sys.stderr)
    sys.exit(2)

data = json.load(sys.stdin)
tool = data.get("tool_name", "")
inp = data.get("tool_input") or {}
WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}


def block(msg):
    print(f"Blocked by autonomy-guardrails: {msg}", file=sys.stderr)
    sys.exit(2)


def match(path, patterns):
    p = Path(os.path.expanduser(path))
    absolute = (p if p.is_absolute() else ROOT / p).resolve()
    try:
        rel = str(absolute.relative_to(ROOT))
    except ValueError:
        rel = None
    for pat in patterns:
        expanded = os.path.expanduser(pat)
        if fnmatch.fnmatch(str(absolute), expanded):
            return pat
        if rel is not None and (fnmatch.fnmatch(rel, pat) or fnmatch.fnmatch(absolute.name, pat)):
            return pat
    return None


for key in ("file_path", "path", "notebook_path"):
    target = inp.get(key)
    if not target:
        continue
    if not match(target, CFG.get("secret_path_exceptions", [])):
        hit = match(target, CFG.get("secret_paths", []))
        if hit:
            block(f"{target} matches secret path '{hit}'. Secrets are injected at runtime, never read.")
    if tool in WRITE_TOOLS:
        hit = match(target, CFG.get("never_edit_paths", []))
        if hit:
            block(f"{target} is generated or protected ('{hit}'). Change its source instead.")

if tool == "Bash":
    cmd = inp.get("command", "")
    for rule in CFG.get("blocked_commands", []):
        if re.search(rule["pattern"], cmd):
            block(rule["reason"])
    protected = CFG.get("protected_branches", ["main", "master"])
    for m in re.finditer(r"\bgit\s+push\b([^;&|]*)", cmd):
        args = [a for a in m.group(1).split() if not a.startswith("-")]
        if any(re.search(rf"(^|:)(refs/heads/)?{re.escape(b)}$", a) for a in args[1:] for b in protected):
            block("Never push to a protected branch; open a PR.")
        if len(args) <= 1:  # bare push: target is the current branch
            try:
                branch = subprocess.run(["git", "branch", "--show-current"], cwd=ROOT,
                                        capture_output=True, text=True, timeout=10).stdout.strip()
            except Exception:
                branch = ""
            if branch in protected:
                block(f"You're on protected branch '{branch}'; push a feature branch and open a PR.")
    if CFG.get("test_before_commit") and re.search(r"\bgit\s+commit\b|\bjj\s+(commit|describe)\b", cmd):
        test = CFG.get("test_command")
        if test:
            try:
                result = subprocess.run(test, shell=True, cwd=ROOT, capture_output=True,
                                        text=True, timeout=CFG.get("test_timeout_seconds", 600))
            except subprocess.TimeoutExpired:
                block(f"Tests timed out ({test}); commit blocked.")
            if result.returncode != 0:
                tail = (result.stdout + result.stderr)[-2000:]
                block(f"Tests failed ({test}); fix them before committing.\n{tail}")

sys.exit(0)
