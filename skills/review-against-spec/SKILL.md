---
name: review-against-spec
description: "Check a diff against the spec it was built from: requirements missing or partial, behavior nobody asked for, and requirements implemented wrong, each quoting the spec line. Use for /review-against-spec, usually after building from a /write-spec spec."
disable-model-invocation: true
argument-hint: "[fixed point: commit, branch, tag] [spec path]"
---

# review-against-spec

In Claude Code, read [the Claude Code adapter](../../docs/harness/claude-code.md) once per session before you follow this skill. It maps the Cursor names in code-buddy skills to Claude Code.

**Does the code do what the spec asked, no less and no more?** Report only. Don't fix.

Boundaries: bugs against intent are **review-adversarially**. Breakage outside the diff is **trace-change-impact**. Style and naming are out of scope here.

## Steps

1. **Pin the fixed point.** Use the commit, branch, or tag the user gave. Otherwise use `main` and say so. The diff is `git diff --merge-base <ref>` plus `git ls-files --others --exclude-standard`. The commits are `git log <ref>..HEAD --oneline`. Confirm `git rev-parse <ref>` resolves and the diff is non-empty before going on. If `--merge-base` is refused, diff against `git merge-base <ref> HEAD` instead. Never fall back to `<ref>...HEAD`, which drops uncommitted work.
2. **Find the spec**, in this order:
   1. A path the user passed.
   2. Issue references in the commit messages (`#123`, `Closes #45`), read with `gh issue view`.
   3. A file under `docs/specs/` or `specs/` that matches the branch or feature name.
   4. Otherwise ask the user where it is. If there is none, stop and say there is nothing to review against.
3. **Review.** Spawn one `delegate-worker` on the judgment model, per the Subagents section of code-buddy's `rules/RULES.md`. The first line of its kickoff is `Read <code-buddy root>/rules/WORKER.md before anything else.` Give it the diff commands, the commit list, the spec path or fetched text, and this brief:

   > Compare the diff with the spec. Report: (a) requirements the spec asked for that are missing or partial; (b) behavior in the diff the spec didn't ask for (scope creep); (c) requirements that look implemented but where the implementation looks wrong. Quote the spec line and cite `file:line` for each finding. Read the code, don't guess from names. Do not edit files. Under 400 words.

4. **Report.** Check two findings against the code yourself. Then give the worker's findings under **Missing**, **Not asked for**, and **Wrong**, and end with one line: the count per group and the worst finding. Say "no findings" for an empty group.
