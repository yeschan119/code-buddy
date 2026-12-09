"""Open/close code-buddy gates — usage: gate.py <build|danger|testfile> <on [minutes] | on run (build only) | off | status> | gate.py autonomy <off|status>"""
import math
import sys
import time

from common import (AUTONOMY_GATE, RUN_MODE, autonomy_files, disable_autonomy, gate_file, read_gate_expiry,
                    resolve_project_dir, write_gate)

GATE_LABELS = {"build": "Build approval gate", "danger": "Dangerous command gate", "testfile": "Test file commit gate",
               AUTONOMY_GATE: "Autopilot autonomy"}
# Irreversible commands and test commits open briefly; the build gate opens for a working session.
DEFAULT_MINUTES = {"build": 30, "danger": 15, "testfile": 15}
# Slash command that operates each gate.
GATE_COMMANDS = {"build": "code-buddy:break-ground", "danger": "code-buddy:open-gate", "testfile": "code-buddy:test-commit-gate"}
MAX_MINUTES = 480


def open_gate(gate_name, project_dir, minutes):
    if not 1 <= minutes <= MAX_MINUTES:
        raise SystemExit(f"x minutes must be between 1 and {MAX_MINUTES}: {minutes}")
    expiry = int(time.time()) + minutes * 60
    write_gate(gate_name, project_dir, expiry)
    print(f"🔓 {GATE_LABELS[gate_name]} open for {minutes} min (expires {time.strftime('%H:%M', time.localtime(expiry))})"
          f" — when done, /{GATE_COMMANDS[gate_name]} off")


def open_run_gate(gate_name, project_dir):
    write_gate(gate_name, project_dir, RUN_MODE)
    print(f"🔓 {GATE_LABELS[gate_name]} open in run mode (no expiry) — when the run ends, /{GATE_COMMANDS[gate_name]} off")


def close_gate(gate_name, project_dir):
    gate_file(gate_name, project_dir).unlink(missing_ok=True)
    print(f"🔒 {GATE_LABELS[gate_name]} locked")


def print_status(gate_name, project_dir):
    expiry = read_gate_expiry(gate_name, project_dir)
    if expiry == math.inf:
        print(f"🔓 {GATE_LABELS[gate_name]} open — run mode, until /{GATE_COMMANDS[gate_name]} off")
        return
    remaining = expiry - int(time.time())
    if remaining > 0:
        print(f"🔓 {GATE_LABELS[gate_name]} open — {remaining // 60}m {remaining % 60}s left")
    else:
        print(f"🔒 {GATE_LABELS[gate_name]} locked")


def run_autonomy(action, project_dir):
    """Autonomy turns on only from the user's prompt, so only off and status are commands."""
    label = GATE_LABELS[AUTONOMY_GATE]
    if action == "on":
        raise SystemExit(f"x {label} turns on only from /code-buddy:autopilot or a prompt ending with 묻지 말고 진행")
    if action == "off":
        disable_autonomy(project_dir)
        print(f"🔒 {label} off")
        return
    sessions = [path.read_text().strip() for path in autonomy_files(project_dir)]
    print(f"🔓 {label} on for session {', '.join(sessions)}" if sessions else f"🔒 {label} off")


def main(argv):
    max_args = 3 if argv[1:2] == ["on"] else 2
    if not 2 <= len(argv) <= max_args or argv[0] not in GATE_LABELS or argv[1] not in ("on", "off", "status"):
        raise SystemExit(__doc__)
    gate_name, action = argv[0], argv[1]
    project_dir = resolve_project_dir({})
    if gate_name == AUTONOMY_GATE:
        run_autonomy(action, project_dir)
        return
    if action == "on":
        minutes_text = argv[2] if len(argv) > 2 else str(DEFAULT_MINUTES[gate_name])
        if minutes_text == RUN_MODE:
            # Only the build gate may stay open; danger and testfile stay short-lived by design.
            if gate_name != "build":
                raise SystemExit(f"x run mode is only for the build gate: {gate_name}")
            open_run_gate(gate_name, project_dir)
            return
        if not minutes_text.isdigit():
            raise SystemExit(f"x minutes must be a number: {minutes_text}")
        open_gate(gate_name, project_dir, int(minutes_text))
    elif action == "off":
        close_gate(gate_name, project_dir)
        if gate_name == "build":
            disable_autonomy(project_dir)
    else:
        print_status(gate_name, project_dir)


if __name__ == "__main__":
    main(sys.argv[1:])
