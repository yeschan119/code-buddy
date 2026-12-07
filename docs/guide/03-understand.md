# Understand the code before changing it

Editing code you don't understand is how subtle regressions ship, and that's as true for the agent as for you. Agents usually fail in one of two ways. They misread what you want, or they don't have the context to do the work right. [What goes in a prompt](./02-how-work-flows.md#what-goes-in-a-prompt) handles the first. This page handles the second.

code-buddy gives you four ways in. `/explain-how-it-works` explains what the code does now. `/explain-why-it-is` digs up the reasons it's shaped that way. `/explain` blends both into one explanation. `/restore-recent-context` rebuilds your own recent context on a topic. Each one also makes the agent explain itself in words you can check. That's how you supervise an agent that may know the code better than you do.

![A detective studies a machine schematic with a magnifying glass while robots fetch case files; the evidence board behind her links clues under /explain-how-it-works and /explain-why-it-is.](./images/understanding.jpg)

## Start with a read-only investigation

When the cause is unclear, ask for findings, not a fix:

```text
investigate why background jobs time out every few hours. give me what we know, what data you used, and your best hypotheses. don't change any code yet.
```

"don't change any code yet" routes this to the [answer-read-only manual](../../manuals/answer-read-only.md). It traces the code, adds `/explain-why-it-is` for questions about motivation, and returns a cited explanation. For a choice between options, it returns a recommendation with a trade-offs table. Asking "what data you used" makes the agent separate its evidence from its guesses. When the findings point at a fix, start the fix as a new task. That task goes through the approval gate before any code changes.

## Trace behavior with `/explain-how-it-works`

```text
/explain-how-it-works do we dedupe notifications? is there an n+1 when we look up subscribers?
```

Ask the question you actually have. [`/explain-how-it-works`](../../skills/explain-how-it-works/SKILL.md) reads the code and answers at the level of a senior engineer onboarding you onto the subsystem, with the runtime flow, the key types, and the non-obvious parts. It starts one read-only subagent that explores the code and writes the explanation.

## Dig up history with `/explain-why-it-is`

```text
/explain-why-it-is was the retry limit set to five? does the reason still hold?
```

[`/explain-why-it-is`](../../skills/explain-why-it-is/SKILL.md) answers from the record, not the code. It reads the commits and PR discussions that introduced the code and each later change, and looks at other sources when that trail is thin. The answer cites what the authors wrote, marks the agent's own inferences as inferences, and says what the record does not answer, because "nobody wrote down why" is itself an answer.

The two compose naturally. `do why first then how` is a good prompt when you suspect the history explains the mess.

## Actually understand it with `/explain`

```text
/explain how this PR changes retries. convince me it fixes the cause and not the symptom.
```

[`/explain`](../../skills/explain/SKILL.md) is for when a summary isn't enough. It runs `/explain-how-it-works` and `/explain-why-it-is`, for a small change maybe just one of them, and weaves the findings into a plain explanation that builds up diagram by diagram. It asks your level first: junior gets analogies and every term unpacked, mid gets the real files, commands, and reasons, senior gets the decisions, the alternatives dropped, and the risks. Name the level to skip the question, as in `/explain senior how this PR changes retries`. The "convince me" framing is worth reusing. It turns the explanation into an argument you can test instead of a tour.

It works on the agent's own choices too:

```text
/explain why you implemented it this way and not with a queue. what did you trade off, and why?
```

Teaching helps the agent as much as you. An agent that has to explain its work must read the code and back each claim with evidence, instead of stating it confidently and moving on.

## Rebuild your own context with `/restore-recent-context`

```text
/restore-recent-context catch me up on the export work from last week
```

[`/restore-recent-context`](../../skills/restore-recent-context/SKILL.md) mines your own recent chats plus the shared record (issues, prior fixes, errors still firing) and hands back a brief on where things stand and what's next. Your old chats hold context that a fresh agent lacks, so start new work on an old topic by loading it first, then hand over the new input:

```text
/restore-recent-context my work on the virtualized list from yesterday, then read this bug report.
```

If you want to resume one specific chat, that's the resume-prior-work manual below, not `/restore-recent-context`.

## Take over prior work with resume-prior-work

When another agent (or you, last week) left a branch mid-flight:

```text
take over this branch. read the decision log, figure out what's done, and continue from there. don't redo finished work.
```

The [resume-prior-work manual](../../manuals/resume-prior-work.md) treats the prior trail as authoritative. It reconstructs the branch state and decisions, names the resume point, and verifies inherited claims against the original goal instead of re-deriving everything from scratch.

**Pitfall:** don't skip this page's skills because "the agent will read the code anyway." An agent that starts editing without a traced model tends to fix the symptom at the first plausible spot. `/explain-how-it-works` first is cheaper than the second bug.

Next: [Design the change](./04-design.md).
