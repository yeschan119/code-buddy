---
name: autopilot
description: Run one task end to end without asking. Typing this command is the approval for the task, commits and PR creation included; PR merge, pushing to the default branch, and irreversible commands still stop. User-run only.
argument-hint: "[task] (if omitted, the work in progress in this session)"
disable-model-invocation: true
---

# /code-buddy:autopilot

Task: `$ARGUMENTS`

The prompt hook has turned on autopilot autonomy for this session. Code edits, commit, push to a feature branch, and `gh pr create` now pass the hooks without a prompt.

- Run the task under the autopilot exception in the Work gate section of `rules/RULES.md`: match a manual, skip the approval report, and run the manual end to end per **proceed-on-reversible**.
- Still stop for the Autonomy "always pause" list, PR merge, and pushing to the default branch.
- When the task ends, success or dead end, run `build off` with the gate command from the session context. It also ends autonomy, so a later task in this session goes back through the work gate.
- With no task given, the task is the work in progress in this session: the request being worked on, or the plan or approval report just discussed. State in one line which task you took, then run it. Ask only when the session holds no work at all.
