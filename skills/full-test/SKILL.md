---
name: full-test
description: Run the repo's full test suite once. Typing this command is the only way a full run is allowed; without it a hook blocks a pytest run that names no tests. User-run only.
argument-hint: "[what to run] (if omitted, the repo's whole test suite)"
disable-model-invocation: true
---

# /code-buddy:full-test

Arguments: `$ARGUMENTS`

The prompt hook has allowed full test runs for this session until the user's next prompt.

1. Find the repo's own full-test command (CI workflow, README, package config). Arguments narrow which suite to run.
2. Run it once, in the background if it may take more than two minutes. Don't repeat the full run to collect extra detail; rerun only the failing files.
3. Report passed, failed and skipped counts, how long it took, and the cause of each failure. Say which failures the base already has.

Don't fix failures unless the user asked for that; code edits still go through the work gate.
