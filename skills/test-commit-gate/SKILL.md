---
name: test-commit-gate
description: Test file commit gate — temporarily allows or locks committing test files (test_*.py, *.test.ts, tests/, etc.). User-run only.
argument-hint: "[on [minutes] | off | status] (if omitted, on)"
disable-model-invocation: true
---

# /code-buddy:test-commit-gate

Arguments: `$ARGUMENTS`

Run `testfile $ARGUMENTS` with the gate command from the session context. With no arguments, run `testfile on`. Relay its output and don't chain it with other commands. After `on`, carry on with the work in progress in this session instead of stopping.

- Before opening, the list of test files to commit, their line counts, and the reason must already have been reported to the user. If a bare run opened the gate before that report, report the list first, then carry on with the commit.
- Recommend `/code-buddy:test-commit-gate off` once the commit is done.
- Default 15 minutes, max 480 minutes.
