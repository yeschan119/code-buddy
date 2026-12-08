---
name: danger
description: Dangerous command gate — temporarily allows or locks irreversible commands (force push·reset --hard·rm -rf·DROP). User-run only.
argument-hint: "on [minutes] | off | status"
disable-model-invocation: true
---

# /code-buddy:danger

Arguments: `$ARGUMENTS`

Run `danger $ARGUMENTS` with the gate command from the session context. With no arguments, `danger status`. Relay only its output and don't chain it with other commands.

- Even while open, state the impact and recovery method before each irreversible command.
- Recommend `/code-buddy:danger off` as soon as the work is done.
- Default 15 minutes, max 480 minutes.
