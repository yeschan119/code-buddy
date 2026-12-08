---
name: explain
description: "Explain a body of work plainly so a person actually understands it, at the level they pick: junior, mid, or senior. Asks the level first unless it is given, then runs the `show-code-walkthrough` and `show-design-rationale` skills and weaves what they find into one explanation. Use for /explain, '설명해', '설명해 줘', 'teach me this', 'help me really understand X', 'explain this change or subsystem to me'."
argument-hint: "[junior|mid|senior] [what to explain]"
---

# explain

In Claude Code, read [the Claude Code adapter](../../docs/harness/claude-code.md) once per session before you follow this skill. It maps the Cursor names in code-buddy skills to Claude Code.

**You explain what a thing is, how it works, and why it's built that way, in one plain account at the level the person picked. The goal is that they understand it, not that you change anything.**

## Pick the level first

If the arguments or the request name a level, use it and don't ask: `junior` (주니어, 신입, 초급), `mid` (미드, 중급, 실무), `senior` (시니어, 고급). Otherwise ask once with `AskQuestion` before explaining anything. One question, header `Level`, these three options, none marked recommended:

- **junior**: a new developer. Analogies and pictures, every term unpacked.
- **mid**: two to five years in. The real files, commands, and settings, and why each is that way.
- **senior**: structure and decisions. What was chosen, what was dropped and why, risks and limits.

If `AskQuestion` is unavailable, show the same three as an A/B/C list and wait. If the request doesn't say what to explain, explain the most recent work in the conversation and name it in the first sentence. If you can't tell, ask for the target in the same question.

| Level | Lead with | Include | Leave out |
|---|---|---|---|
| junior | one sentence on what it is, in everyday words | an analogy per part (a `part \| like \| does` table works well), numbered steps, each term explained where it first appears, the build-up diagrams, then one whole-flow picture at the end | options, numbers, edge cases |
| mid | one sentence on what it is | real file paths, commands, and config keys so they could redo or change it, a line of why for each choice, how to run, change, and debug it, problems hit along the way | analogies, basic terms |
| senior | one sentence on the design | boundaries and dependencies, each decision with the alternative dropped and why, risks (security, cost, failure, scale, ops), what to change later and when | analogies, basic terms, step-by-step mechanics |

[examples/junior.md](examples/junior.md) shows the junior level.

## Explain

Explain sits on top of `show-code-walkthrough` and `show-design-rationale`. Get your bearings on what the work is and what it touches, then run `show-code-walkthrough` for how it works and `show-design-rationale` for why it's that way. Those are real skill invocations that do their own digging. Blend what they find into one plain explanation at the chosen level, lead with what matters to the person, and go deeper when they ask. Reword freely for teaching, with one exception. Keep `show-design-rationale`'s confidence language intact (its hedges are findings, not style).

1. Decide the few things they should walk away understanding. Choose them from the level, why they're asking (about to change it, reviewing it, debugging it, new to it), and what they already know, read from the conversation, not quizzed out of them. Put the depth where their question is.
2. Let `show-code-walkthrough` and `show-design-rationale` do the work, don't redo it. Read the code yourself to get oriented, then run them in parallel and combine the results. Match the size to the question. Run both for a subsystem, maybe one is enough for a small change. Don't explain from memory. Say what you couldn't confirm and mark inferences as inferences.
3. Start with a plain definition. Name the thing and say what it is in general terms, with its common name if it has one. Then tie it to the case in front of you ("in X, we use this to ...") and build from there at the chosen level. For each part, explain the idea so it clicks: the problem it solves and how it actually works. Walk through what happens as the person does the thing when that is what makes it land. Listing functions and constants is reference, not teaching. Don't print framing labels ("the one idea to hold onto", "the key insight", "at its core", "TL;DR"). Give the smallest complete answer first, then stop. Add layers when they ask. Never a wall of text.
4. Keep it a conversation, not a lecture or a performance. Offer to go deeper or move on, and follow their lead. No quizzes. No pacing theater. Don't print "Pause", don't ask them to say it back, and don't flag a part as important or hard. Just say it. When you would pause, stop and let them respond. Running one-shot with no live human, deliver it cleanly and put any offer to go deeper at the end.
5. Show, don't only tell, and build the picture up diagram by diagram. Open the diff, the code, or the debugger when that is the fastest way to land it. Draw when a picture lands faster than words. For anything with three or more moving parts, draw a short series where each diagram redraws the last and adds a single part, so the reader watches the system assemble. To teach a flow from A to B to C, draw it three times: A to B, then add C, then add the return edge or the next piece. Match the medium to the idea. A mermaid or text diagram fits a flow or structure where the labels carry the meaning. When the idea is spatial, like layout, overlap, scroll position, or a before and after, reach for the image-generation tool and draw it marker-on-whiteboard style with a few short labels. A single simple point needs no figure.

Write every response through the **remove-ai-tells** skill, in the user's language, the way you'd explain it to a colleague at that level. Be tight, not terse. Cut filler and hedging, keep the part that makes it click. State the concrete mechanism, not a framing or a preview of what is coming. No em dashes. Prefer periods over commas. Keep each sentence to one or two commas. Give each concept one name and keep it. Avoid mirror sentences and tidy closers ("the rest follows", "it all falls out").

**Reply:** the explanation itself, never a report about what you did. Lead with the main point, then the plain account of what it is, how it works, and why, at the chosen level. End with one line offering the other levels, e.g. "`/explain mid` or `/explain senior` for more depth".
