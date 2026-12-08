# Steer with principle names

code-buddy ships 24 principles as individual skills. Their index lives in the Principles section of [`rules/RULES.md`](../../rules/RULES.md), which is in context every session. The agent reads a principle's full skill when the task triggers it, and names each applied principle in its reply along with the decision it changed.

You don't invoke principles. You use their names to steer. Each name points at a complete rule the agent has already read, so one phrase redirects the work more precisely than a paragraph of instructions.

## Steering in practice

Say the agent is about to bolt a new adapter onto three existing ones:

```text
apply delete-before-adding. delete the obsolete adapters first, then design what's left.
```

Say it claims success because the build passed:

```text
apply prove-on-real-artifact. run the real import flow and show me the written records.
```

Say two parallel attempts are about to write to the same branch:

```text
apply split-shared-state. give each attempt its own worktree, no locks.
```

Each phrase lands because the rule behind it is specific. The agent still has to say, in its reply, which decision the rule changed. A principle citation with no decision behind it means the agent named the rule without applying it.

## The 24, briefly

The core principles decide how much to build and when to rethink the design:

- [smallest-change](../../skills/principle-smallest-change/SKILL.md) prefers deletion and the smallest change that solves the problem.
- [types-before-logic](../../skills/principle-types-before-logic/SKILL.md) chooses the core data structures before writing logic.
- [redesign-as-foundational](../../skills/principle-redesign-as-foundational/SKILL.md) integrates a new requirement as if it had been there from day one.
- [test-the-premise](../../skills/principle-test-the-premise/SKILL.md) writes down the premise that two or more failed fixes shared and tests it directly before the next fix.
- [delete-before-adding](../../skills/principle-delete-before-adding/SKILL.md) removes dead weight before building on top of it.
- [reduce-reader-load](../../skills/principle-reduce-reader-load/SKILL.md) collapses layers and hidden state a reader must hold in their head.
- [converge-to-target](../../skills/principle-converge-to-target/SKILL.md) converges rewrites on the target design instead of preserving throwaway compatibility states.
- [user-delight-first](../../skills/principle-user-delight-first/SKILL.md) chooses the user's result over implementation convenience.
- [prototype-alternatives](../../skills/principle-prototype-alternatives/SKILL.md) builds two or three competing prototypes when there's no precedent.
- [build-tool-not-hand](../../skills/principle-build-tool-not-hand/SKILL.md) builds the script that does or proves the work, so a reviewer can rerun it. When an agent keeps doing the same thing by hand, have it write the tool or skill it wishes it had. If a script can do a step the same way every time, use the script, and save agents for the judgment calls.

The architecture principles decide where state, validation, and compatibility live:

- [encode-domain-structure](../../skills/principle-encode-domain-structure/SKILL.md) encodes repeated rules in one structure, not scattered conditionals.
- [guard-at-boundaries](../../skills/principle-guard-at-boundaries/SKILL.md) validates at the boundary and trusts internal types.
- [strict-types](../../skills/principle-strict-types/SKILL.md) makes illegal states unrepresentable.
- [idempotent-operations](../../skills/principle-idempotent-operations/SKILL.md) converges retries on the same end state.
- [migrate-then-delete-legacy](../../skills/principle-migrate-then-delete-legacy/SKILL.md) migrates and deletes in one wave.
- [split-shared-state](../../skills/principle-split-shared-state/SKILL.md) removes the sharing before adding coordination.

The verification principles define what counts as proof:

- [prove-on-real-artifact](../../skills/principle-prove-on-real-artifact/SKILL.md) verifies the real artifact, not a proxy.
- [fix-root-cause](../../skills/principle-fix-root-cause/SKILL.md) reproduces and traces to the cause before changing code.
- [verify-in-small-units](../../skills/principle-verify-in-small-units/SKILL.md) ends each small unit in a check before starting the next.
- [test-observable-behavior](../../skills/principle-test-observable-behavior/SKILL.md) asserts what the code's users can observe, so a test fails when that behavior breaks and survives a change to the internals.
- [explain-measurements](../../skills/principle-explain-measurements/SKILL.md) names what limits a measured number and rules out that it measured something else, before anyone trusts or reports it. [`/benchmark-list`](../../skills/benchmark-list/SKILL.md) turns it into seven questions you answer from real runs.

The delegation principles keep parallel work sane:

- [offload-bulk-context](../../skills/principle-offload-bulk-context/SKILL.md) routes bulk reading to subagents and keeps findings in the main chat.
- [proceed-on-reversible](../../skills/principle-proceed-on-reversible/SKILL.md) proceeds on reversible work and presents the result. It applies only when you opt in with `/code-buddy:never-block`.

And one meta principle:

- [enforce-lessons-in-code](../../skills/principle-enforce-lessons-in-code/SKILL.md) turns advice you've repeated twice into a lint, check, or script. [`/prevent-repeat-mistakes`](../../skills/prevent-repeat-mistakes/SKILL.md) applies it to a whole repo, as shown in [Make it yours](./09-make-it-yours.md#fix-the-environment-with-prevent-repeat-mistakes).

Don't memorize the list. Skim it now, then come back when you catch the agent doing something a name here would have prevented. That's how the vocabulary sticks.

Next: [Make it yours](./09-make-it-yours.md).
