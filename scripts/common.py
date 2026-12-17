"""Shared utilities for code-buddy hooks — reading the payload, gate state, emitting hook decisions."""
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path

# Gate state lives in the user's home, not the project — so it never dirties the repo or slips into a commit.
GATE_ROOT = Path.home() / ".claude" / "code-buddy" / "gates"
# Gate file content for a gate that stays open until `off` (autonomous runs have no fixed length).
RUN_MODE = "run"
# Autopilot autonomy: one state file per session (autonomy-<session>.unlock), so sessions never share or overwrite it.
AUTONOMY_GATE = "autonomy"
# Ship approval: a commit & pr / drive-pr / open-pr prompt approves commit, push and PR creation until the next prompt.
SHIP_GATE = "ship"
# Full test approval: only a typed /code-buddy:full-test allows a full suite run, until the next prompt.
FULL_TEST_GATE = "fulltest"
UNSAFE_NAME_CHARS = re.compile(r"[^A-Za-z0-9_-]")


def read_payload():
    try:
        return json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return {}


def find_repository_root(path):
    try:
        result = subprocess.run(["git", "-C", path, "rev-parse", "--show-toplevel"],
                                capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    return result.stdout.strip() or None


def resolve_project_dir(payload):
    """Inside a git repo, normalize to the top level — so the key matches even if the gate was opened and checked from different subfolders."""
    start = os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd") or os.getcwd()
    return os.path.realpath(find_repository_root(start) or start)


def gate_file(gate_name, project_dir):
    project_key = hashlib.sha1(project_dir.encode()).hexdigest()[:12]
    return GATE_ROOT / project_key / f"{gate_name}.unlock"


def read_gate_expiry(gate_name, project_dir):
    try:
        content = gate_file(gate_name, project_dir).read_text().strip()
    except OSError:
        return 0
    if content == RUN_MODE:
        # Run mode is build-only, even if someone writes "run" into a danger/testfile gate by hand.
        return math.inf if gate_name == "build" else 0
    try:
        return int(content)
    except ValueError:
        return 0


def is_gate_open(gate_name, project_dir):
    return read_gate_expiry(gate_name, project_dir) > time.time()


def write_gate(gate_name, project_dir, content):
    path = gate_file(gate_name, project_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"{content}\n")


def autonomy_gate_name(session_id):
    return f"{AUTONOMY_GATE}-{UNSAFE_NAME_CHARS.sub('_', session_id)}"


def autonomy_files(project_dir):
    return sorted(gate_file(AUTONOMY_GATE, project_dir).parent.glob(f"{AUTONOMY_GATE}-*.unlock"))


def enable_autonomy(project_dir, session_id):
    """Turn on autopilot autonomy for this session only. The hooks read it directly, so no project-wide gate is opened."""
    write_gate(autonomy_gate_name(session_id), project_dir, session_id)


def is_autonomous(payload, project_dir):
    """True only for a session that turned autonomy on."""
    session_id = (payload.get("session_id") or "").strip()
    return bool(session_id) and gate_file(autonomy_gate_name(session_id), project_dir).exists()


def prompt_approval_file(gate_name, session_id, project_dir):
    return gate_file(f"{gate_name}-{UNSAFE_NAME_CHARS.sub('_', session_id)}", project_dir)


def set_prompt_approval(gate_name, project_dir, session_id, approved):
    """Record or clear what this session's prompt approved. Each prompt sets it again, so it lasts one request."""
    path = prompt_approval_file(gate_name, session_id, project_dir)
    if approved:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"{session_id}\n")
    else:
        path.unlink(missing_ok=True)


def is_prompt_approved(gate_name, payload, project_dir):
    session_id = (payload.get("session_id") or "").strip()
    return bool(session_id) and prompt_approval_file(gate_name, session_id, project_dir).exists()


def disable_autonomy(project_dir):
    """Turn autonomy off for every session of the project. gate.py runs without a session id, so it cannot pick one."""
    for path in autonomy_files(project_dir):
        path.unlink(missing_ok=True)


def emit_decision(decision, reason):
    """Emit a PreToolUse decision (deny|ask). The reason is shown to both Claude and the user."""
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": decision,
            "permissionDecisionReason": reason,
        }
    }, ensure_ascii=False))
