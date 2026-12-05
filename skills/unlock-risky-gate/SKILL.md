---
name: unlock-risky-gate
description: Risky-operation gates — temporarily allows or locks irreversible commands (danger: force push·reset --hard·rm -rf·DROP) or committing test files (testfile: test_*.py, *.test.ts, tests/, etc.). User-run only.
argument-hint: "danger | testfile  on [minutes] | off | status"
disable-model-invocation: true
---

# /code-buddy:unlock-risky-gate

Arguments: `$ARGUMENTS`

The first argument names the gate: `danger` or `testfile`. Run `<gate> <rest>` with the gate command from the session context; with only a gate name, `<gate> status`; with no arguments, run `danger status` and `testfile status` one after the other. Relay only the output and don't chain it with other commands.

- `danger`: even while open, state the impact and recovery method before each irreversible command. Recommend `/code-buddy:unlock-risky-gate danger off` as soon as the work is done.
- `testfile`: before opening, the list of test files to commit, their line counts, and the reason must already have been reported to the user. Recommend `/code-buddy:unlock-risky-gate testfile off` once the commit is done.
- Default 15 minutes, max 480 minutes.
