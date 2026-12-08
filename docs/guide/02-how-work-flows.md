# How work flows

There is no command to start code-buddy. A session-start hook loads [`rules/RULES.md`](../../rules/RULES.md) into every session, so you just say what you want. The agent matches one of twenty-two manuals, copies that manual's steps into the todo list, runs the read-only steps, and stops for your approval before it edits code. Then it calls the other skills as the steps need them. In this page you learn what a good prompt looks like, and how little of one you actually need.

![A dispatcher pulls a switch lever to route robots on rail handcars toward lit gates, under a departure board listing the bug-fix, feature, and read-only manuals.](./images/router.jpg)

## What happens to your prompt

```mermaid
flowchart TD
    A[Your prompt] --> B[RULES.md, loaded every session]
    B --> D{Match the task}
    D -->|Read-only question| E[answer-read-only]
    D -->|Defect| F[fix-bug-with-evidence]
    D -->|New behavior| G[build-feature]
    D -->|Structure only| H[restructure-keep-behavior]
    D -->|Measured slowness| I[fix-slowness]
    D -->|Large work or no match| J[plan-large-change]
    E --> R[Report]
    F --> L[Read-only steps]
    G --> L
    H --> L
    I --> L
    J --> L
    L --> M{Approval table}
    M -->|Approved| N[build, then implement]
    N --> K[Verify with a fresh delegate-worker and report]
```

The diagram shows the common routes. There are also manuals for pushing a metric toward a target (improve-metric-loop), diagnosing live symptoms and captured profiles (diagnose-live-symptom, diagnose-profile-artifact), prototypes (prototype-to-decide), pixel-exact UI (match-ui-pixels), writing and evaluating skills (write-skill, eval-prompt-change), long unattended runs (run-until-done), opening a PR (open-pr), driving a PR to merge-ready (drive-pr-to-ready), landing a verified stack (land-verified-stack), running a PR queue or a stack on autopilot (autopilot-merge, autopilot-stack-prs), taking over prior work (resume-prior-work), pausing safely (pause-work-safely), multi-phase plans (plan-phases), and worktree cleanup (prune-worktrees). The Manuals table in [`RULES.md`](../../rules/RULES.md) lists them, and the [manual directory](../../manuals/) has the full set.

## The approval gate

A manual that changes code stops after its read-only steps (trace, investigate, design) and shows you a table: investigation summary, implementation direction, rationale, trade-off, impact scope, and verification plan. Nothing edits code, runs a migration, commits, or deploys before you approve. Approve the direction, and the agent opens the build approval gate with `/code-buddy:build` and implements exactly what you approved. Anything it suggests beyond that needs its own approval.

To skip the stop for one task, say so in the prompt:

```text
/code-buddy:never-block add a --json flag, text output stays byte-identical, verify both.
```

`/code-buddy:never-block <task>`, or a prompt ending with "묻지 말고 진행", counts as approval for that task, commits and PR included. The agent still stops before anything irreversible, such as a force-push to a shared branch, a deploy, or deleting data.

Outside never-block, commit, push, opening a PR, and merging each need your explicit approval. "Go ahead" approves the implementation, not a commit.

## Say the goal, not the ceremony

You don't write a spec. You say what's wrong or what you want, plus anything you already know that saves the agent time:

```text
users get two notifications after a retry. repro first, then fix and verify.
```

That's a fix-bug-with-evidence prompt. "repro first" is a real constraint, not politeness, and the manual honors it. Watch the todo list fill with the fix-bug-with-evidence steps.

## What goes in a prompt

A useful prompt carries up to five things, and each one fits in a sentence:

- **The goal.** Say what's wrong, or what you want.
- **The done check.** It must be able to pass or fail. "Make it better" and "work on it for an hour" aren't checks.
- **The proof you want to see.** Ask for the real command output, a video of the flow, the stored value, or a before-and-after number.
- **What you already know.** A symptom, a repro step, a log line, or a link saves the agent a search.
- **The real constraints.** "repro first", "don't change any code yet", "zero behavior change", and "let me review before proceeding" each change what the agent does.

Here's one prompt with all five:

```text
the csv export drops its last row since yesterday's deploy. failing job id is 4812. repro first, then fix. done means the 60k-row fixture exports every row. show me the row counts before and after.
```

Two things are worth leaving out:

- **The how.** Say what to achieve, and leave the agent room to find a better path than the one you'd pick. The same goes for a list of skills, covered in the pitfall below.
- **Your theory of the cause, at first.** A stated guess narrows the search to wherever you pointed. Let the agent restate the problem before you share your hunch.

For a noisy report, such as a long thread or a vague bug, make the restatement the first step:

```text
read this thread. restate the underlying issue in your own words, in plain english. don't change any code yet.
```

A misreading shows up in the restatement, before any code exists. Correct it there, and it costs you one message instead of one wrong fix. For the restatement alone, with no manual, run [`/restate-user-goal`](../../skills/restate-user-goal/SKILL.md). It restates what the agent thinks your goals are and what problem you're trying to solve.

When you're unsure whether a prompt is aimed right, run [`/deepen-task-prompt`](../../skills/deepen-task-prompt/SKILL.md) on it before you send it:

```text
/deepen-task-prompt write a migration guide for the v2 config format.
```

The agent says what a top professional would do that you didn't ask for, the rawest material they would start from, the methods and tools they would use, and what other than you or the agent would show the result is right. Then it rewrites your prompt to ask for exactly that, deeper but not bigger. The rewrite asks the agent to prototype any choice an experiment can settle and to recommend an option from what it observed, and it leaves product and preference choices to you. It doesn't do the task. Read the rewrite, then send it as your next prompt.

When you can't name what you're after, run [`/name-the-concept`](../../skills/name-the-concept/SKILL.md) on your own description and files first:

```text
/name-the-concept the settings page saves some fields right away and others only on submit, and people lose edits.
```

The agent gives 8 to 12 expert terms, ranked by how much each would change what you build. Each comes with the part of your description it names, a real project that uses it, with the link checked, and what it lets you ask an agent for. It also borrows terms from 2 or 3 neighboring fields that solved the same problem under other names, and says where each analogy breaks. Then it rewrites your description with the new words. Send the rewrite, or run `/deepen-task-prompt` on it.

## Follow up short

When the conversation already carries the context, the prompt shrinks to almost nothing. All of these are enough:

```text
do it
```

```text
continue
```

```text
keep going until done
```

Short works because the manual holds the structure, and the rules stay in context on every turn. After an approval table, "do it" is your approval for that direction. Your words carry the intent, and the rules carry the rigor.

## Switch tasks with "new task"

A long chat accumulates context from the last task. When you change subjects, say so:

```text
new task. figure out why the cache entry survives logout. don't change any code yet.
```

"new task" tells the agent to re-match rather than continue the prior manual. "don't change any code yet" pins this one to answer-read-only. Without those two phrases, an agent mid-build-feature tends to treat your question as the next feature step.

## Give parallel work its own machine

If you run several agents against one repository on one computer, they will fight over the working tree, the ports, and the build output. The cleanest isolation is a [cloud subagent](https://cursor.com/docs/subagents#cloud-subagents). Each one gets its own VM and branch, so it can install dependencies, run your app, and record video of the result without touching your machine. Type `/in-cloud` before the task, or ask the parent chat to hand work to cloud subagents.

When the work has to stay local, ask for a worktree up front:

```text
new task. branch off <base> in a fresh worktree, then port the parser change there.
```

Each task in its own branch and worktree means no agent stomps another's files. Worktrees cost disk and machine resources, so a laptop runs only a handful at once. The [open-pr manual](../../manuals/open-pr.md) already works from a worktree for code changes, so mostly you only say this when a specific base or location matters.

Worktrees accumulate. When disk gets tight, ask:

```text
what's eating my disk? prune the worktrees that are safe to prune.
```

The [prune-worktrees manual](../../manuals/prune-worktrees.md) classifies every worktree by merge state, uncommitted work, and which chats still touch it. It deletes only what that evidence clears and pauses for your call on anything holding uncommitted work.

## Leave it running

When you step away, say what done means and go:

```text
im stepping away. keep going until the migration check reports zero old callers. log your decisions.
```

Work you'll review later routes through [`/plan-large-change`](../../skills/plan-large-change/SKILL.md), which designs the run's phases and keeps a [`/log-decisions`](../../skills/log-decisions/SKILL.md) decision log. [Run work while you sleep](./07-overnight.md) covers the full overnight contract.

**Pitfall:** don't enumerate skills in your prompt ("use /sketch-types-first, then /compete-parallel-drafts, then /review-adversarially..."). The manual already sequences them, and a hand-written sequence usually reorders or drops steps the manual would have kept. Name a skill only when you want to override a specific choice.

Read [`RULES.md`](../../rules/RULES.md) itself for the full routing rules.

Next: [Understand the code](./03-understand.md).
