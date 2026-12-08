---
name: review-adversarially
description: "Use for \"interrogate\", \"adversarial review\", \"challenge this\", \"stress test this code\", \"find blind spots\", or \"tear this apart\". Adversaries, each attacking from a different lens, try to break a change or design, and only findings proven by a run survive."
disable-model-invocation: true
---

# review-adversarially

In Claude Code, read [the Claude Code adapter](../../docs/harness/claude-code.md) once per session before you follow this skill. It maps the Cursor names in code-buddy skills to Claude Code.

Adversaries try to break a change or a design, each from a different lens. Their spread comes from the lens, not from the model. A finding survives only when a run proves it. Report the findings. Do not apply fixes.

## Frame

The scope is what the user names. Otherwise it is the branch diff from its merge base with the base branch, through the working tree. State the intent with the **restate-user-goal** skill, from the user's message, the spec when one exists, the commits, and the PR description. Never take intent from the code under review. Ask the user when the intent is unclear.

## Fan out

Pick the lenses. Drop a lens the scope can't reach, such as concurrency in code with no shared state or retries, and say why in one line. Keep at least two.

| Lens | Attacks |
|---|---|
| **Inputs and edges** | empty, maximum, and malformed values a current caller or user can pass, error and early-return paths |
| **State and concurrency** | ordering, retries, double runs, partial failure, crash midway |
| **Contracts and callers** | callers outside the diff, serialized formats, DB columns, API responses, other readers of the same data |
| **Intent vs behavior** | what the code does against the restated intent, including cases the intent implies but nobody wrote down |

Spawn one adversary per lens in one message, in the background, as `generalPurpose`, each in its own isolated worktree (in Claude Code, `isolation: "worktree"`) per the **split-shared-state** principle skill. Don't create worktrees by hand. Tell each adversary to copy in the scope's uncommitted changes first. Every adversary runs on the model in the `interrogate reviewers` line of the code-buddy model rule, by default `claude-opus-5-5-xhigh-fast`. If that line lists several models, it is the old panel shape: use its first entry and say so. Pick the reasoning level per the Subagents section of code-buddy's `rules/RULES.md`. Give each adversary the scope, the intent, its lens, and this brief:

> Break this change from your lens: <lens and what it attacks>. Stay inside that lens; other adversaries cover the rest. Prove each finding with a run against the real code, such as a failing test, a repro script, or command output that shows the wrong behavior. For a design or plan, run a prototype or probe the current tree. Keep repros in your own worktree. Report each finding with a title, the exact command, the output it printed, and the output the intent requires. Leave out anything you did not run. That covers style, naming, structure, and risks that need a future change to matter. No findings is a valid result.

If an adversary returns nothing, continue with the rest and note the dropout.

## Verify

Verify each finding per **compete-parallel-drafts** Phase F by rerunning its command. Keep a finding when the output shows the failure and the failure breaks the intent. Drop a finding whose only trigger is an argument value no current caller or user passes. That covers argument values only, never concurrency, ordering, or failure modes. Drop the rest. Merge findings that share a root cause.

Lenses find different failures, so the verdict keeps every verified finding, not one adversary's list.

## Output

- **Intent**: the restatement.
- **Findings**: for each verified finding, the command, its output, how it breaks the intent, and the lenses that found it. Say "no verified findings" when none survive.
- **Lenses**: the lenses run and any dropped with the reason.
- **Dropped**: for each lens, the count of dropped findings and why.
- **Leftovers**: the adversary worktrees and branches still in the repo, with the command that removes them. Offer to remove them; don't remove them unasked.
