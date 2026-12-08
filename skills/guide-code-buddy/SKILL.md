---
name: guide-code-buddy
description: Guides users through code-buddy setup, how the always-on rules and approval gate work, and picking the skill, manual, or principle for a task. Type /guide-code-buddy with a question.
disable-model-invocation: true
---

# guide-code-buddy

In Claude Code, read [the Claude Code adapter](../../docs/harness/claude-code.md) once per session before you follow this skill. It maps the Cursor names in code-buddy skills to Claude Code.

Answer the user's question about code-buddy, hand them a prompt they can send, and link the file the answer came from. For a help question, don't start the work. The user asked how, and a code-buddy run spends real tokens, so let them send the prompt.

A message that asks for work, such as "use code-buddy to fix this bug", is not a help question. Do the work under [`RULES.md`](../../rules/RULES.md), which is already in context: match a manual, run its read-only steps, and stop at the approval table.

This file maps questions to the skills and guide pages that hold the answers. Those files own the details. Read the file you route to before you quote it, and trust it when it disagrees with this map. The links here point into the installed plugin, which the user may not be able to open, so give the user the file's public copy: `https://github.com/cursor/plugins/blob/main/pstack/` followed by its path.

## Find out what they need

Infer the need from the message and the conversation. A named situation, such as "which skill reviews a PR?", goes straight to its section. If the need is still unclear, ask one multiple-choice question with these options, then answer only the section they pick:

- Get set up
- Start a task
- Pick a skill for a situation
- Fix a run that went wrong
- Make code-buddy my own

Check the state that changes the answer, and mention it only when it does:

- No `~/.cursor/rules/code-buddy-models.mdc` means `/assign-agent-models` hasn't run for this user, so every role uses its default model.
- No `verify-*` skill or other app harness in the project means agents have no scripted way to drive the app. Mention `/create-app-verifier` when the question is about proving a change works.
- No formal verification skill in the project means no property is checked past what tests reach. Mention `/create-formal-verifier` when the question is about a race, an invariant, or another case tests rarely hit. When one exists and the code it covers changed after the commit it records as last in sync, mention `/sync-formal-verifier` if the question touches that code.

When the model rule is missing and it matters, ask whether the user wants to pick a model for each role and a reasoning budget now. It matters when the user is new, the question is about setup or cost, or the answer depends on which models run. Ask at most once per chat. If the need is also unclear, ask both questions together. Offer two choices:

- Now: give them `/assign-agent-models` to type, and answer their question too.
- Later: answer their question, and add one line saying every role keeps its default model until they run `/assign-agent-models`.

## Get set up

1. Install with `/plugin install code-buddy@code-buddy` in chat, or from Customize in the sidebar.
2. Run [`/assign-agent-models`](../assign-agent-models/SKILL.md). It asks for a reasoning budget, maps a model to each role, and writes a rule. The rule applies to new chats. Then it offers once each to generate a verification skill and a formal verification skill for the project, unless the project already has one.
3. Start a new chat and describe a real task: a goal and a check that can pass or fail. A session-start hook loads [`RULES.md`](../../rules/RULES.md) into every session, so there is no mode to turn on.

Installing loads the rules into every new session. Skills run when the user types them or when a manual step calls them. Only `/assign-agent-models` loads from the user's words. The [README](../../README.md) and [guide page 1](../../docs/guide/01-setup.md) have the details. Offer to word their first prompt with them, per [`references/prompting.md`](references/prompting.md).

If cost is the worry, say where the tokens go and how to spend fewer. code-buddy spends extra tokens on subagents and review panels. Rerun `/assign-agent-models` and pick a smaller budget or cheaper models. A role set to `auto` or `inherit-parent` runs on the chat's model, which saves tokens when the chat runs on Auto or a cheaper model. A shorter panel list runs fewer subagents, one for each entry. For a small, obvious edit, say so, and the agent skips the heavy steps.

code-buddy is built for Cursor, and it also installs in Claude Code with `/plugin marketplace add yeschan119/code-buddy`, then `/plugin install code-buddy@code-buddy`. There, each command takes a `code-buddy:` prefix, such as `/code-buddy:assign-agent-models`. The [Claude Code adapter](../../docs/harness/claude-code.md) maps the Cursor names, and a step that needs a Cursor-only feature, such as Bugbot or Automations, is skipped with a one-line note.

Other tools can read the skills, because they use the Agent Skills format. But most workflow skills, including `/explain-how-it-works` and `/explain`, spawn Cursor subagents, some with per-role models, the rules load through a session-start hook, and `/loop` is a Cursor feature, so those parts may not work there.

## Start a task

The user just describes the task. [`RULES.md`](../../rules/RULES.md) is in context every session, so the agent matches the task to a manual in `manuals/<name>.md`, copies its steps into the todo list, and runs the other skills as the steps need them. A good prompt states the goal and how to tell it's done. It doesn't list skills, because a hand-written sequence tends to drop or reorder steps the manual would keep. Read [`references/prompting.md`](references/prompting.md) before you help word one. [Guide page 2](../../docs/guide/02-how-work-flows.md) has examples.

A manual that changes code has an approval gate:

- The agent runs the read-only steps (trace, investigate, design), then shows a table: investigation summary, implementation direction, rationale, trade-off, impact scope, and verification plan. It stops there.
- After the user approves, the agent opens the build approval gate with `/code-buddy:build` and implements only the approved direction.
- `/code-buddy:never-block <task>`, or a prompt ending with "묻지 말고 진행", is the approval for that task, commits and PR included. The agent still stops before irreversible work: force-push to a shared branch, deploys, data deletion, customer messages.
- Otherwise commit, push, PR, and merge each need explicit approval. Commit messages and PR descriptions are written in the user's language, in detail: changes, verification, and impact scope.

Mid-chat, "new task" makes the agent match a fresh manual. Each manual's steps spawn `code-buddy:delegate-worker` subagents, and a fresh delegate-worker that didn't write the code runs the verification plan. To get the same style from a subagent of your own, spawn it with `subagent_type: "code-buddy:delegate-worker"`.

## Pick a skill

The default answer is to describe the task and let the matched manual run the other skills when its steps need them. Name a skill directly when the user wants more or less of something than the manual gives. Read the skill before you recommend it, and give one example prompt.

| The user wants to | Skill |
|---|---|
| Do any non-trivial task with rigor | No command. Describe the task, and [`RULES.md`](../../rules/RULES.md) matches a manual |
| Check that the agent understood their goal and the problem before it starts | [`/restate-user-goal`](../restate-user-goal/SKILL.md) |
| Be interviewed about open product or scope decisions before any design or code | [`/grill-me`](../grill-me/SKILL.md) |
| Be interviewed like `/grill-me` and have the project's glossary and ADRs written as decisions settle | [`/grill-with-docs`](../grill-with-docs/SKILL.md) |
| Turn what the conversation settled into a spec file, with no new questions | [`/to-spec`](../to-spec/SKILL.md) |
| Send a decision they can't answer alone to someone else as a questionnaire | [`/to-questionnaire`](../to-questionnaire/SKILL.md) |
| Get outside facts from primary sources saved as a cited note in the repo | [`/research`](../research/SKILL.md) |
| Get a prompt rewritten deeper, not bigger, before sending it: what a top professional would add, their raw material and methods, and an outside check. It returns the prompt and doesn't do the task | [`/deepen-task-prompt`](../deepen-task-prompt/SKILL.md) |
| Learn the expert words for what they're building, including words borrowed from neighboring fields, with every cited source checked, and get their description rewritten with them | [`/name-the-concept`](../name-the-concept/SKILL.md) |
| Know how code works now, or where new code should live | [`/explain-how-it-works`](../explain-how-it-works/SKILL.md) |
| Know why code is shaped this way, or where a number came from | [`/explain-why-it-is`](../explain-why-it-is/SKILL.md) |
| Understand a change or subsystem, explained plainly at your level (junior, mid, senior) | [`/explain`](../explain/SKILL.md) |
| Catch up on their own recent work on a topic | [`/restore-recent-context`](../restore-recent-context/SKILL.md) |
| Catch up on what changed in this chat since their last message, in plain words and small visuals, with every item waiting on them listed and decidable from the reply alone | [`/catch-me-up`](../catch-me-up/SKILL.md) |
| Catch up like `/catch-me-up`, in a short subtitled video of slides, with the waiting calls as text under it | [`/catch-me-up-video`](../catch-me-up-video/SKILL.md) |
| Know what a small diff could break outside itself | [`/trace-change-impact`](../trace-change-impact/SKILL.md) |
| Settle types and module shape before code that crosses a function boundary | [`/sketch-types-first`](../sketch-types-first/SKILL.md) |
| Get several attempts at one brief, merged into the best one | [`/compete-parallel-drafts`](../compete-parallel-drafts/SKILL.md) |
| Run parallel checks over slices, or race workers, as cloud agents | [`/fan-out-workers`](../fan-out-workers/SKILL.md) |
| Get a diff reviewed without picking how: routes to the light, spec, or adversarial review by size and risk | [`/review`](../review/SKILL.md) |
| Get a cheap review of a small change: correctness and repo standards side by side | [`/review-light`](../review-light/SKILL.md) |
| Have subagents attack a diff from different lenses and keep only findings a run proves | [`/review-adversarially`](../review-adversarially/SKILL.md) |
| Check a diff against the spec it was built from: missing, not asked for, implemented wrong | [`/review-against-spec`](../review-against-spec/SKILL.md) |
| Fix a bug test-first when a cheap local test exists | [`/test-first`](../test-first/SKILL.md) |
| Apply TypeScript rules to `.ts` or `.tsx` work | [`/apply-typescript-rules`](../apply-typescript-rules/SKILL.md) |
| Strip comments before review, using a reviewer that didn't write them | [`/purge-comments`](../purge-comments/SKILL.md) |
| Clean AI tells out of prose | [`/remove-ai-tells`](../remove-ai-tells/SKILL.md) |
| Write docs, an RFC, a README, a PR description, or a commit message to a standard | [`/write-technical-docs`](../write-technical-docs/SKILL.md) |
| Hear the last reply again in plain words | [`/say-it-plainly`](../say-it-plainly/SKILL.md) |
| Give agents a scripted way to drive the app and prove behavior | [`/create-app-verifier`](../create-app-verifier/SKILL.md) |
| Bring a verification skill and its feature map back in line with the app | [`/sync-app-verifier`](../sync-app-verifier/SKILL.md) |
| Formally verify a race, invariant, or other property that tests rarely reach | [`/create-formal-verifier`](../create-formal-verifier/SKILL.md) |
| Bring a formal verification back in line after the code it covers changed, and learn whether a failure is drift or a bug | [`/sync-formal-verifier`](../sync-formal-verifier/SKILL.md) |
| Show a PM or designer what the user sees as a chart checked by a TLA+ model, with the shortest path to each state that breaks a rule | [`/model-check-states`](../model-check-states/SKILL.md) |
| Vet a performance number before reporting or acting on it | [`/benchmark-list`](../benchmark-list/SKILL.md) |
| Run a large or cross-cutting change, or one to review after stepping away | [`/plan-large-change`](../plan-large-change/SKILL.md) |
| Keep a decision log during a run, and review it afterward | [`/log-decisions`](../log-decisions/SKILL.md) |
| Pick a model for each role and a reasoning budget | [`/assign-agent-models`](../assign-agent-models/SKILL.md) |
| Turn their own working habits into a personal style skill | [`/capture-my-workstyle`](../capture-my-workstyle/SKILL.md) |
| Record what a session taught in `.claude/lessons.md` and get proposed skill edits | [`/learn-from-session`](../learn-from-session/SKILL.md) |
| Stop agents from repeating the same mistakes in this repo | [`/prevent-repeat-mistakes`](../prevent-repeat-mistakes/SKILL.md) |
| Build a page whose buttons wake a Grok Bot over a webhook | [`/build-bot-webhook-ui`](../build-bot-webhook-ui/SKILL.md) |
| Find their way around code-buddy | `/guide-code-buddy` |

If a skill directory next to this one is missing from the table, read its frontmatter and route by its description. The `principle-*` directories are covered under principles below.

Close calls:

- `/explain-how-it-works` explains what the code does. `/explain-why-it-is` explains the reasons. `/explain` runs one or both and explains the result plainly.
- `/compete-parallel-drafts` gives every worker the same brief and merges the best parts. `/fan-out-workers` splits work into slices or a race and returns one report.
- `/review-adversarially` reviews the diff. `/trace-change-impact` looks for breakage outside the diff and proves the one fact that makes the change safe.
- `/restore-recent-context` rebuilds context across recent chats. `/catch-me-up` covers only this chat since the user's last message. Resuming one specific chat or branch is the resume-prior-work manual.
- `/plan-large-change` designs one rigorous run. The run-until-done manual drives one task to a finish condition.

Not in code-buddy:

- `control-cli` and `control-ui` ship in the `cursor-team-kit` plugin.
- `/loop` and `/create-skill` are Cursor built-ins.
- code-buddy has no `/orchestrate` skill. If the slash menu shows `/orchestrate`, another plugin provides it.

## Manuals and principles

Manuals are step lists in `manuals/<name>.md`, not skills, so they have no slash command. Describing the task picks one, and these phrases name one directly:

- "babysit this pr" or "check on pr 123" runs drive-pr-to-ready. It drives the PR to merge-ready and stops there. It doesn't merge unless the user explicitly asks to merge, land, or ship.
- "land the stack" runs land-verified-stack.
- "take over this branch" runs resume-prior-work.
- "pause safely" runs pause-work-safely.
- "full autopilot on this queue" runs autopilot-merge. "autopilot, don't merge" runs autopilot-stack-prs.
- "run the eval manual" runs eval-prompt-change.

A phrase such as "babysit this pr" can also start Cursor's own skill for the same job. The Manuals table in [`RULES.md`](../../rules/RULES.md) lists every manual. [Guide page 6](../../docs/guide/06-verify-and-ship.md) covers opening, driving, and landing a PR.

code-buddy has no planning skill. Cursor's Plan Mode works alongside it. For work that spans phases or stacked PRs, asking for a plan runs the [plan-phases manual](../../manuals/plan-phases.md), which writes the plan and doesn't implement it. For a design question, the [prototype-to-decide manual](../../manuals/prototype-to-decide.md) or `/sketch-types-first` settles it in code first.

Principles are one-rule skills indexed in the Principles section of [`RULES.md`](../../rules/RULES.md). The agent reads one when the task triggers it and cites it in its reply. The user rarely invokes one. They steer with the names instead, as in "apply prove-on-real-artifact. show me the real output." Typing `/principle-<name>` still loads one on demand. [Guide page 8](../../docs/guide/08-principles.md) lists them.

## Fix a run that went wrong

| Symptom | Fix |
|---|---|
| The rules don't seem to apply | They load through a session-start hook. Start a new chat, and check that the plugin is installed and enabled. |
| The agent stops at an approval table on every task | That's the work gate. Approve the table, or run `/code-buddy:never-block <task>` for a task that should run end to end. |
| A hook blocked a code edit | The build approval gate is closed. Go back to the approval table. After approval, the agent opens it with `/code-buddy:build`. |
| A question got treated as the next step of the last task | Say "new task", or say "don't change any code yet" for a read-only question. |
| A new model choice had no effect | The rule from `/assign-agent-models` applies to new chats. Start one. |
| Runs cost more than expected | See the cost paragraph under Get set up. |
| A skill didn't load on its own | Only `/assign-agent-models` loads from the user's words. The others load when the user types them or when a manual step runs them, and no manual runs every skill. |
| Parallel agents overwrote each other | Give each agent its own worktree, or run them as cloud agents, which each get their own machine. |
| An overnight run moved but finished nothing | `/loop` needs a check that can pass or fail, not a duration. See [guide page 7](../../docs/guide/07-overnight.md). |
| The reply claims success from a green build | Ask for the real command, flow, stored value, or profile. That's the prove-on-real-artifact principle. |

For a run that drifts, [`references/prompting.md`](references/prompting.md) has one-line steers. [Guide page 10](../../docs/guide/10-recipes-and-pitfalls.md) has more pitfalls and the recipes worth copying.

## Make code-buddy my own

- [`/capture-my-workstyle`](../capture-my-workstyle/SKILL.md) drafts a personal style skill from the user's own history, to use alongside the code-buddy rules.
- [`/learn-from-session`](../learn-from-session/SKILL.md) after a session records its lessons in `.claude/lessons.md` and proposes skill edits the user approves.
- `write a skill for <workflow>` runs the write-skill manual. The eval-prompt-change manual tests a skill change blind.
- Fix a misbehaving skill in its own PR, not inside the feature work where it went wrong.

[Guide page 9](../../docs/guide/09-make-it-yours.md) covers each of these.

## Reply

Lead with the answer. Give at most one example prompt in a code block, adapted from [`references/recipes.md`](references/recipes.md) when one fits, then the link to that file. Keep it short unless the user asked for the whole map.
