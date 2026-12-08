---
name: review-light
description: "Light review of a small diff on two axes, side by side: Correctness (bugs, missed error paths, broken callers) and Standards (the repo's documented rules plus a code-smell baseline). Reads the code, runs no repros, makes no worktrees. Use for /review-light, or when the review router picks it for a small, low-risk change."
argument-hint: "[fixed point: commit, branch, tag]"
---

# review-light

In Claude Code, read [the Claude Code adapter](../../docs/harness/claude-code.md) once per session before you follow this skill. It maps the Cursor names in code-buddy skills to Claude Code.

**Two axes, two readers, never merged.** Code can follow every rule and still be wrong, or be right and break every rule. Report only. Don't fix.

Boundaries: spec conformance is **review-against-spec**. Run-proven attacks on risky or large changes are **review-adversarially**. The **review** skill picks among the three.

## 1. Pin the fixed point

Use the commit, branch, or tag the user gave. Otherwise use `main` and say so. The diff is `git diff --merge-base <ref>` plus `git ls-files --others --exclude-standard`. The commits are `git log <ref>..HEAD --oneline`. Confirm `git rev-parse <ref>` resolves and the diff is non-empty. If `--merge-base` is refused, diff against `git merge-base <ref> HEAD`. Never fall back to `<ref>...HEAD`, which drops uncommitted work.

## 2. Find the standards

List every file that says how code here should be written: `rules/STYLE.md` when code-buddy's rules apply, `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING.md`, `CODING_STANDARDS.md`, and lint or format configs. Skip what a linter or formatter already enforces.

## 3. Spawn both readers in parallel

Spawn two `delegate-worker`s in one message on the verification model, per the Subagents section of code-buddy's `rules/RULES.md`. The first line of each kickoff is `Read <code-buddy root>/rules/WORKER.md before anything else.` Give both the diff commands and the commit list, and tell both not to edit files.

**Correctness reader** brief:

> Find what this diff gets wrong: logic bugs, off-by-ones, missed error and empty-input paths, resources not released, and callers outside the diff that the change breaks (grep them). Cite `file:line` for each finding and the input or call that would trigger it. Read the code; don't run it, and don't guess from names. Mark a finding "inferred" when you couldn't trace it end to end. Leave out style, naming, and risks that need a future change to matter. Under 400 words. No findings is a valid result.

**Standards reader** brief: the standards files from step 2, the smell baseline below pasted in full, and:

> Report (a) every place the diff breaks a documented standard, citing the file and the rule, and (b) any baseline smell you see, naming it and quoting the hunk. Documented breaches can be hard violations. Baseline smells are always judgment calls, and a documented standard overrides the baseline. Skip what tooling enforces. Under 400 words.

### Smell baseline

Fowler, *Refactoring* ch. 3. Each reads *what it is* → *how to fix*.

- **Mysterious Name**: a name that doesn't reveal what it does or holds → rename; if no honest name comes, the design is murky.
- **Duplicated Code**: the same logic shape in more than one hunk or file → extract it, call it from both.
- **Feature Envy**: a method that reaches into another object's data more than its own → move it onto that data.
- **Data Clumps**: the same few fields or params travel together → bundle them into one type.
- **Primitive Obsession**: a primitive or string standing in for a domain concept → give the concept its own small type.
- **Repeated Switches**: the same `switch` or `if` cascade on the same type recurs → one map or polymorphism both sites share.
- **Shotgun Surgery**: one logical change forces scattered edits across many files → gather what changes together.
- **Divergent Change**: one module edited for several unrelated reasons → split it so each changes for one reason.
- **Speculative Generality**: abstraction, params, or hooks for needs nobody has → delete; inline until a real need shows.
- **Message Chains**: long `a.b().c().d()` navigation → hide the walk behind one method.
- **Middle Man**: a class or function that mostly delegates → call the real target directly.
- **Refused Bequest**: a subclass that ignores most of what it inherits → composition instead of inheritance.

## 4. Report

Check the two findings that matter most by reading the code yourself, without running it, and drop any that don't hold. Then give the readers' findings under `## Correctness` and `## Standards`, lightly cleaned, not merged or reranked across axes. End with one line: the count per axis and the worst finding within each.
