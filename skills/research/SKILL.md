---
name: research
description: "Investigate a question against primary sources (official docs, source code, specs, first-party APIs) in a background worker, and save the cited findings as a Markdown file in the repo. Use for /research, or when a design decision waits on outside facts."
argument-hint: "[question] (if omitted, the work in progress in this session)"
---

# research

In Claude Code, read [the Claude Code adapter](../../docs/harness/claude-code.md) once per session before you follow this skill. It maps the Cursor names in code-buddy skills to Claude Code.

Spawn a `delegate-worker` in the background so you keep working while it reads. The first line of its kickoff is `Read <code-buddy root>/rules/WORKER.md before anything else.` Then give it the question and this brief:

1. Investigate against primary sources: official docs, source code, specs, first-party APIs. Not a secondary write-up of them. Follow every claim back to the source that owns it.
2. Write the findings to one Markdown file, with a source link on every claim. Mark anything you inferred rather than read.
3. Save it where the repo already keeps such notes. If it keeps none, write `docs/research/<slug>.md` and say so.

When it finishes, read the file, check two of its citations yourself, and report the path with a three-line summary.
