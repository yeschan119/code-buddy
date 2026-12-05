# The code-buddy guide

code-buddy works best when you stop micromanaging the agent. You describe what you want and how you'll know it's done. The always-on rules in [`rules/RULES.md`](../../rules/RULES.md) pick the playbook, stop for your approval before any code changes, run the other skills as the steps need them, and show you the evidence. This guide teaches that habit with realistic prompts.

Here's what you'll learn:

1. [Set up code-buddy](./01-setup.md). Install the plugin and pick your models.
2. [How work flows](./02-how-work-flows.md). Give a goal, approve the plan, and watch the playbook run.
3. [Understand the code](./03-understand.md). A read-only investigation, then `/explain-how-it-works`, `/explain-why-it-is`, `/teach-the-work`, and `/restore-recent-context` before you edit anything.
4. [Design the change](./04-design.md). `/sketch-types-first`, `/compete-parallel-drafts`, `/fan-out-workers`, `/review-adversarially`, prototypes, and plans before code locks in a shape.
5. [Build and clean the change](./05-build-and-clean.md). The build playbooks, `/test-first`, `/remove-ai-tells`, and `/purge-comments`.
6. [Verify and ship](./06-verify-and-ship.md). Prove behavior on the real app, formally verify what tests rarely reach, vet numbers with `/benchmark-list`, then open a focused PR and drive it to merged.
7. [Run work while you sleep](./07-overnight.md). Trust before loops, an overnight contract, a decision log you can audit, and Projects and automations that scale past one agent.
8. [Steer with principle names](./08-principles.md). The 24 names that redirect an agent mid-task.
9. [Make it yours](./09-make-it-yours.md). Your own style skill, `/prevent-repeat-mistakes` for repeated mistakes, and how to test a skill change.
10. [Recipes and pitfalls](./10-recipes-and-pitfalls.md). Prompts to copy and mistakes to skip.

Read the pages in order the first time. After that, each page stands alone.

When you're stuck, or can't tell which skill fits, type [`/guide-code-buddy`](../../skills/guide-code-buddy/SKILL.md) with your question:

```text
/guide-code-buddy which skill should i use to review this branch?
```

It answers, hands you a prompt to send, and links the skill or guide page the answer came from. It doesn't start the work, because a code-buddy run spends real tokens, so you send the prompt when you're ready. It runs only when you type it.

## If you only remember one thing

Give the agent a goal and a way to check it, in your own words:

```text
the export writes duplicate rows when a retry lands mid-run. repro first, then fix and verify.
```

You don't need to name a playbook or list skills. "repro first" and a checkable outcome are all the routing signal the rules need. The agent matches the fix-bug-with-evidence playbook, copies the steps into a todo list, investigates, and shows you an approval table before it edits code. Once you approve, it calls the right skills as each step fires.

Next: [Set up code-buddy](./01-setup.md).
