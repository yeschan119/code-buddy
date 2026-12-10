---
name: open-gate
description: Dangerous command gate — temporarily allows or locks irreversible commands (force push·reset --hard·rm -rf·DROP). User-run only.
argument-hint: "[on [minutes] | off | status] (if omitted, on)"
disable-model-invocation: true
---

# /code-buddy:open-gate

Arguments: `$ARGUMENTS`

Run `danger $ARGUMENTS` with the gate command from the session context. With no arguments, run `danger on`. Relay its output and don't chain it with other commands. After `on`, carry on with the work in progress in this session instead of stopping.

- Even while open, state the impact and recovery method before each irreversible command.
- Recommend `/code-buddy:open-gate off` as soon as the work is done.
- Default 15 minutes, max 480 minutes.
