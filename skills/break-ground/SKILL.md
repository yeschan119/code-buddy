---
name: break-ground
description: Build approval gate — opens or locks code edits in the current repo. Claude opens it right after the user approves the work-gate table; the user can open it directly for a quick fix. Also return to the work gate in rules/RULES.md when a code-buddy hook blocks an edit.
argument-hint: "[on [minutes|run] | off | status] (if omitted, on)"
---

# /code-buddy:break-ground

Arguments: `$ARGUMENTS`

Run `build $ARGUMENTS` with the gate command from the session context. With no arguments, run `build on`. Relay its output and don't chain it with other commands via `&&`. After `on`, carry on with the work in progress in this session instead of stopping. The no-argument default is for the user; when Claude runs this skill it always passes explicit arguments.

- The gate opens at only two points: right after the work-gate approval in `rules/RULES.md` (Claude runs `build on 240`, and the user allows it in the confirmation prompt), or when the user runs this skill. A `/code-buddy:autopilot` or "…묻지 말고 진행" prompt does not open it; it lets code edits through for that one session only.
- `on run` keeps it open with no expiry for **marathon**; lock it with `off` when the run ends, which also ends autopilot autonomy.
- Even if the user opened it directly, state the matched manual in one line before editing. Run `build off` when finished. Default 30 minutes, max 480 minutes.
