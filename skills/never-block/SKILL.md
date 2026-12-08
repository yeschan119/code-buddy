---
name: never-block
description: Run one task end to end without asking. Typing this command is the approval for the task, commits and PR creation included; PR merge, pushing to the default branch, and irreversible commands still stop. User-run only.
argument-hint: "<task>"
disable-model-invocation: true
---

# /code-buddy:never-block

Task: `$ARGUMENTS`

The prompt hook has turned on never-block autonomy for this session. Code edits, commit, push to a feature branch, and `gh pr create` now pass the hooks without a prompt.

- Run the task under the never-block exception in the Work gate section of `rules/RULES.md`: match a manual, skip the approval report, and run the manual end to end per **principle-proceed-on-reversible**.
- Still stop for the Autonomy "always pause" list, PR merge, and pushing to the default branch.
- When the task ends, success or dead end, run `build off` with the gate command from the session context. It also ends autonomy, so a later task in this session goes back through the work gate.
- With no task given, ask for one and do nothing else.
