"""UserPromptSubmit hook — reminds Claude to match a work request to a playbook and name it on the reply's first line."""
import json
import re

from common import read_payload

# Seen by Claude only; the user is never asked anything.
REMINDER = (
    "[code-buddy] If this message asks for work (a code change, an investigation or diagnosis, a PR), "
    "pick one playbook from the Playbooks table in code-buddy's rules/RULES.md (code-buddy root is in the session context) "
    "and state it on the first line of your reply, written in the user's language, "
    "e.g. `Playbook: fix-bug-with-evidence`. If none fits, use plan-large-change. "
    "Skip this for chat or a simple question. Code changes still go through the work gate."
)
# A slash command is one token like /name or /plugin:name; a path such as /Users/x.py is not.
SLASH_COMMAND = re.compile(r"^/[\w.:-]+(\s|$)")


def main():
    payload = read_payload()
    prompt = payload.get("prompt") if isinstance(payload, dict) else None
    if not isinstance(prompt, str):
        return
    prompt = prompt.strip()
    if not prompt or SLASH_COMMAND.match(prompt):
        return
    print(json.dumps({
        "hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": REMINDER}
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
