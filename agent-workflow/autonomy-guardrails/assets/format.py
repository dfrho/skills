#!/usr/bin/env python3
"""autonomy-guardrails PostToolUse formatter: formats every file Claude edits,
so formatting never depends on the model remembering. Never blocks."""
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR", ".")).resolve()
try:
    cfg = json.loads((ROOT / ".claude/guardrails/config.json").read_text())
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
path = (data.get("tool_input") or {}).get("file_path")
if path:
    cmd = cfg.get("formatters", {}).get(Path(path).suffix)
    if cmd:
        subprocess.run(cmd.replace("{file}", shlex.quote(path)), shell=True, cwd=ROOT,
                       capture_output=True, timeout=60)
sys.exit(0)
