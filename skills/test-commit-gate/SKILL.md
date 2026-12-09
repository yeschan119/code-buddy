---
name: test-commit-gate
description: Test file commit gate — temporarily allows or locks committing test files (test_*.py, *.test.ts, tests/, etc.). User-run only.
argument-hint: "on [minutes] | off | status"
disable-model-invocation: true
---

# /code-buddy:test-commit-gate

Arguments: `$ARGUMENTS`

Run `testfile $ARGUMENTS` with the gate command from the session context. With no arguments, `testfile status`. Relay only its output and don't chain it with other commands.

- Before opening, the list of test files to commit, their line counts, and the reason must already have been reported to the user.
- Recommend `/code-buddy:test-commit-gate off` once the commit is done.
- Default 15 minutes, max 480 minutes.
