---
name: unlock-code-edit
description: Design approval gate — opens or locks code edits in the current repo. Claude opens it right after the user approves the work-gate table; the user can open it directly for a quick fix. Also return to the work gate in rules/RULES.md when a code-buddy hook blocks an edit.
argument-hint: "on [minutes|run] | off | status"
---

# /code-buddy:unlock-code-edit

Arguments: `$ARGUMENTS`

Run `design $ARGUMENTS` with the gate command from the session context. With no arguments, `design status`. Relay only its output and don't chain it with other commands via `&&`.

- The gate opens at only two points: right after the work-gate approval in `rules/RULES.md` (Claude runs `design on 240`, and the user allows it in the confirmation prompt), or when the user runs this skill.
- `on run` keeps it open with no expiry for **run-until-done**; lock it with `off` when the run ends.
- Even if the user opened it directly, state the matched playbook in one line before editing. Run `design off` when finished. Default 30 minutes, max 480 minutes.
