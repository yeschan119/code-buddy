---
name: principle-proceed-on-reversible
description: "Apply when tempted to ask 'should I do X?' on reversible work."
disable-model-invocation: true
---

# principle-proceed-on-reversible

In code-buddy this principle is opt-in: apply it only to a task where the user explicitly said to proceed without asking (`/code-buddy:never-block`, or a prompt ending with "묻지 말고 진행"). Otherwise the code-buddy approval gate in `rules/RULES.md` applies. What still stops is the "always pause" list in the Autonomy section of `rules/RULES.md`.

The human supervises asynchronously. Agents must stay unblocked. Make reasonable decisions, proceed, and let the human course-correct after the fact. Since code changes are reversible and reviewable, a wrong decision usually costs less than blocking.

- Proceed, then present. Do the work, show the result. Don't ask "should I do X?" Do X, explain why.
- Make the system self-healing. When you notice a problem, log it and fix it in the next round.
- Irreversible actions (force-push, delete production data, send external messages) still require confirmation.
- Reversible actions (write code, edit notes, split tasks) should proceed without blocking.
- Product direction comes from the human. Execution should not block.
