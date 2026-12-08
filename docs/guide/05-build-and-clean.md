# Build the change and clean the diff

The build manuals share one discipline. Say what you observed, and let the manual demand the evidence. This page shows what to put in the prompt for each common build task, then the cleanup habit that keeps diffs reviewable.

## Prompt each build manual with what you know

A bug prompt states the symptom and asks for a reproduction first:

```text
this command emits two records after a retry. repro first, then fix and verify.
```

A feature prompt states the behavior and what must not change:

```text
add a --json flag. text output stays byte-identical. verify both forms.
```

A refactoring prompt pins behavior before structure moves:

```text
move parsing into one module, zero behavior change. record the current output first and prove it's unchanged after.
```

A perf prompt states the measurement, not an impression:

```text
startup takes 1.8s on this fixture. trace it, fix the measured cause, show me before and after.
```

Each of these routes to its manual ([fix-bug-with-evidence](../../manuals/fix-bug-with-evidence.md), [build-feature](../../manuals/build-feature.md), [restructure-keep-behavior](../../manuals/restructure-keep-behavior.md), [fix-slowness](../../manuals/fix-slowness.md)), and the manual supplies the steps you didn't type: reproduce before fixing, name the data shape before implementing, pin behavior before restructuring, profile before optimizing. Each one stops for your approval after its read-only steps, before the first code edit.

For sustained improvement of one number, there's the [improve-metric-loop manual](../../manuals/improve-metric-loop.md). Give it the metric, a target, and a floor on attempts, and it loops one hypothesis at a time with a frozen measurement harness. It keeps wins and reverts everything else.

Both perf manuals run [`/benchmark-list`](../../skills/benchmark-list/SKILL.md) on their numbers. fix-slowness vets its baseline and every number after it, and improve-metric-loop vets its harness before freezing it. [Verify and ship](./06-verify-and-ship.md#vet-a-measured-number-with-benchmark-list) shows when to type it yourself.

Sometimes you want the cause before any fix. For a live symptom, such as a leak, an idle CPU spin, or a visual glitch, the [diagnose-live-symptom manual](../../manuals/diagnose-live-symptom.md) instruments the running process. For a profile you already captured, the [diagnose-profile-artifact manual](../../manuals/diagnose-profile-artifact.md) reads the artifact and maps the hot frame to source. Both return a diagnosis, not a fix:

```text
here's a cpuprofile from the slow startup. tell me where the time goes and which source lines own it. no fix yet.
```

## Write the failing test first with `/test-first`

When a bug has a cheap local test path, the whole prompt can be two words:

```text
/test-first implement
```

In context, that's enough. [`/test-first`](../../skills/test-first/SKILL.md) writes the smallest test that fails for the intended reason, then the fix, then reruns the test. If a test would need broad harness setup or brittle mocks, the skill says so and uses the closest executable check instead. Don't force a test where a real command is stronger evidence.

## TypeScript rules

The [types-before-logic](../../skills/principle-types-before-logic/SKILL.md) principle carries concrete TypeScript rules in [`references/typescript.md`](../../skills/principle-types-before-logic/references/typescript.md): discriminated unions, `unknown` at boundaries, exhaustive variants, schema-derived types. The agent reads them when it applies that principle to `.ts` or `.tsx` work.

## Clean before you commit

Before the [open-pr manual](../../manuals/open-pr.md) commits anything, it shows you the commit list and each message and waits for your approval. Commit messages and the PR description are written in your language, in detail: what changed, how it was verified, and the impact scope. The rules apply [`/remove-ai-tells`](../../skills/remove-ai-tells/SKILL.md) to that prose. To clean the code itself, ask in plain words: remove narrating comments, unsupported guards, dead compatibility paths, and unrelated edits.

For prose, `/remove-ai-tells` takes a target and any extra rules you have:

```text
/remove-ai-tells the readme changes, no emdashes
```

You'll develop your own shorthand. The skill reads intent fine from terse prompts like `remove the ai tells, tighten it`.

## Strip the comments with `/purge-comments`

Comments need their own pass, and not from the agent that wrote them. An author defends its comments the way you'd defend yours. So before review, hand them to fresh eyes:

```text
/purge-comments the diff
```

[`/purge-comments`](../../skills/purge-comments/SKILL.md) spawns [Comment Hunter](../../agents/comment-hunter.md), a read-only reviewer with a short keep list: license headers, doc comments on a public API, links that explain what code can't, behavior forced by an external dependency you can't reshape. Everything else goes. A surprise in your own code gets no such pass. The comment comes back as a refactor flag, and `/purge-comments` fixes the flags it accepts at the root cause. When a comment claims a constraint, "do not remove", the skill offers to encode the claim as a type, test, or lint. Either way, the comment comes out.

The division of labor is worth keeping straight. `/remove-ai-tells` cleans slop out of prose, and `/purge-comments` hands the comments to a reviewer who didn't write them.

**Pitfall:** cleanup is not optional polish. A diff with narrating comments and defensive dead weight reads as unfinished to reviewers, and the extra code is where the next bug hides. If the diff feels padded, ask for the cleanup before you approve the commit, not after review calls it out.

Next: [Verify and ship](./06-verify-and-ship.md).
