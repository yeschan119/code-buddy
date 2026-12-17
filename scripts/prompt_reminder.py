"""UserPromptSubmit hook — reminds Claude to match a work request to a manual, and turns on autopilot autonomy when the prompt asks for it."""
import json
import re

from common import (FULL_TEST_GATE, SHIP_GATE, enable_autonomy, find_repository_root, read_payload, resolve_project_dir,
                    set_prompt_approval)

# Seen by Claude only; the user is never asked anything.
REMINDER = (
    "[code-buddy] If this message asks for work (a code change, an investigation or diagnosis, a PR), "
    "pick one manual from the Manuals table in code-buddy's rules/RULES.md (code-buddy root is in the session context) "
    "and state it on the first line of your reply, written in the user's language, "
    "e.g. `Manual: debug-with-proof`. If none fits, use plan-large-change. "
    "Skip this for chat or a simple question. Code changes still go through the work gate."
)
# A slash command is one token like /name or /plugin:name; a path such as /Users/x.py is not.
SLASH_COMMAND = re.compile(r"^/[\w.:-]+(\s|$)")
# The user's own words are the approval for the task, so only an unambiguous directive counts, never a mention:
# the /code-buddy:autopilot command, or 묻지 말고 진행 (진행해, 진행해 줘, 진행하세요) as the prompt's last words.
AUTOPILOT_COMMAND = re.compile(r"^/(code-buddy:)?autopilot(\s|$)")
AUTOPILOT_KO = re.compile(r"(?<![^\s,.!~;])묻지\s?말고\s?진행(?:해\s?(?:줘요|줘|주세요|라|요)?|하세요|하자|하라)?[\s.!~]*\Z")
# Asking to ship is the approval to ship: commit & pr, 커밋하고 pr, drive-pr, open-pr.
# PR may run straight into Korean (PR까지), so only a Latin letter, digit or hyphen ends the match early.
SHIP_REQUEST = re.compile(r"(?:commit\s*(?:&|and|\+|,|/)?\s*|커밋\s*(?:하고|&|및|,|\+|/|후)?\s*|(?<![\w-])(?:drive|open)-)pr(?![A-Za-z0-9-])", re.I)
# A ship phrase under a negation is a mention, not a request.
SHIP_NEGATION = re.compile(r"하지\s?(?:마|말)|\b(?:don'?t|do not|never)\b|절대", re.I)
# Only the typed command approves a full suite run, so a mention of full tests never does.
FULL_TEST_COMMAND = re.compile(r"^/(code-buddy:)?full-test(\s|$)")
SHIP_NOTE = (
    " [code-buddy] This prompt is a ship request: it approves commit, push to a feature branch and PR creation for this "
    "request. Do not ask before committing, pushing or opening the PR; list the commits and base in the final report. "
    "PR merge, pushing to the default branch and force push still need explicit approval."
)
AUTONOMY_NOTE = (
    " [code-buddy] Autopilot autonomy is on for this session: code edits pass the build approval gate and commit, push "
    "and PR creation go through without a prompt, while PR merge, pushing to the default branch, irreversible "
    "commands, sudo and the rest of the Autonomy \"always pause\" list still stop."
)


def wants_autopilot(prompt):
    return bool(AUTOPILOT_COMMAND.match(prompt) or AUTOPILOT_KO.search(prompt))


def record_prompt_approval(gate_name, payload, approved):
    """Set or clear one approval for this session; False when the payload has no session."""
    session_id = (payload.get("session_id") or "").strip()
    if not session_id:
        return False
    set_prompt_approval(gate_name, resolve_project_dir(payload), session_id, approved)
    return True


def turn_on_autonomy(payload):
    """Enable autonomy for this session; False when the payload has no session or the cwd is outside a git repo."""
    session_id = (payload.get("session_id") or "").strip()
    if not session_id:
        return False
    project_dir = resolve_project_dir(payload)
    if not find_repository_root(project_dir):
        return False
    enable_autonomy(project_dir, session_id)
    return True


def main():
    payload = read_payload()
    prompt = payload.get("prompt") if isinstance(payload, dict) else None
    if not isinstance(prompt, str):
        return
    prompt = prompt.strip()
    if not prompt:
        return
    is_slash_command = bool(SLASH_COMMAND.match(prompt))
    context = "" if is_slash_command else REMINDER
    wants_ship = (bool(SHIP_REQUEST.search(prompt)) and not SHIP_NEGATION.search(prompt)
                  and bool(find_repository_root(resolve_project_dir(payload))))
    record_prompt_approval(FULL_TEST_GATE, payload, bool(FULL_TEST_COMMAND.match(prompt)))
    if record_prompt_approval(SHIP_GATE, payload, wants_ship) and wants_ship:
        context += SHIP_NOTE
    if wants_autopilot(prompt) and turn_on_autonomy(payload):
        context += AUTONOMY_NOTE
    if not context:
        return
    print(json.dumps({
        "hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": context.strip()}
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
