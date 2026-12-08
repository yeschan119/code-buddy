"""UserPromptSubmit hook — reminds Claude to match a work request to a manual, and turns on never-block autonomy when the prompt asks for it."""
import json
import re

from common import enable_autonomy, find_repository_root, read_payload, resolve_project_dir

# Seen by Claude only; the user is never asked anything.
REMINDER = (
    "[code-buddy] If this message asks for work (a code change, an investigation or diagnosis, a PR), "
    "pick one manual from the Manuals table in code-buddy's rules/RULES.md (code-buddy root is in the session context) "
    "and state it on the first line of your reply, written in the user's language, "
    "e.g. `Manual: fix-bug-with-evidence`. If none fits, use plan-large-change. "
    "Skip this for chat or a simple question. Code changes still go through the work gate."
)
# A slash command is one token like /name or /plugin:name; a path such as /Users/x.py is not.
SLASH_COMMAND = re.compile(r"^/[\w.:-]+(\s|$)")
# The user's own words are the approval for the task, so only an unambiguous directive counts, never a mention:
# the /code-buddy:never-block command, or 묻지 말고 진행 (진행해, 진행해 줘, 진행하세요) as the prompt's last words.
NEVER_BLOCK_COMMAND = re.compile(r"^/(code-buddy:)?never-block(\s|$)")
NEVER_BLOCK_KO = re.compile(r"(?<![^\s,.!~;])묻지\s?말고\s?진행(?:해\s?(?:줘요|줘|주세요|라|요)?|하세요|하자|하라)?[\s.!~]*\Z")
AUTONOMY_NOTE = (
    " [code-buddy] Never-block autonomy is on for this session: code edits pass the build approval gate and commit, push "
    "and PR creation go through without a prompt, while PR merge, pushing to the default branch, irreversible "
    "commands, sudo and the rest of the Autonomy \"always pause\" list still stop."
)


def wants_never_block(prompt):
    return bool(NEVER_BLOCK_COMMAND.match(prompt) or NEVER_BLOCK_KO.search(prompt))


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
    if wants_never_block(prompt) and turn_on_autonomy(payload):
        context += AUTONOMY_NOTE
    if not context:
        return
    print(json.dumps({
        "hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": context.strip()}
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
