# Set up code-buddy

In this page you install the plugin, pick which models code-buddy uses, and run your first task. Setup is one command plus a short conversation. After install, a session-start hook loads [`rules/RULES.md`](../../rules/RULES.md) into every session, so there is no mode to turn on.

## Install the plugin

In a Cursor chat, run:

```text
/plugin install code-buddy@code-buddy
```

Cursor confirms the plugin is installed.

In Claude Code, run `/plugin marketplace add yeschan119/code-buddy`, then `/plugin install code-buddy@code-buddy`. Claude Code prefixes plugin commands, so each command in this guide takes a `code-buddy:` prefix there, such as `/code-buddy:assign-agent-models`, which writes its model rule to `~/.claude/rules/code-buddy-models.md`. The [Claude Code adapter](../harness/claude-code.md) covers the other differences.

## Pick your models

Run:

```text
/assign-agent-models
```

[`/assign-agent-models`](../../skills/assign-agent-models/SKILL.md) detects the models you have access to, asks for a reasoning budget, shows you each role (code delegates, judgment, the review panels), and asks what you want. Answer the questions. It writes `~/.cursor/rules/code-buddy-models.mdc`, a small rule every code-buddy skill reads.

The defaults are the same as the `large` budget. Code, prose, and judgment run on Opus 5.5 at `xhigh` reasoning, and the review panels and swarm workers run at `high`. No role runs above `xhigh`. Outside a review panel, Fable 5.2 runs only when you name it for a task or after two Opus 5.5 runs of the same brief fail their check. `medium` lowers each role one level and `small` lowers it two, and both spend fewer tokens.

You only override what you care about. A role with no line in the rule keeps the skill's default. To restore a default, delete that role's line. A rerun of `/assign-agent-models` keeps any role whose model differs from the default. When a default changes, a rule written before the change still pins the old default until you run `/assign-agent-models` again. That run replaces the old defaults it recognizes, tells you which, and keeps your other choices. To drop a pin it does not recognize, delete that role's line or the file first.

You might be wondering what happens if you use Auto. Set a role to `inherit-parent` or `auto` and code-buddy omits the subagent `model` field, so the subagent inherits your parent chat model. Both values mean the same thing, and neither is a model slug. For a panel role the value is a list, and one subagent runs per entry, so the list length sets the panel size. Setup also configures `swarm workers`, the default model for every `/fan-out-workers` worker unless a race names a model for each arm.

## Accept the verification offers, or don't

At the end of setup, `/assign-agent-models` looks for a way to prove app behavior in your project, either a `verify-*` skill or an existing harness. If it finds neither, it offers once to generate one with [`/create-app-verifier`](../../skills/create-app-verifier/SKILL.md).

Say yes and it writes `.cursor/skills/verify-<app>/`, a project-local skill that teaches agents to drive your app the way a user does. It proves the skill works once before handing it over. Say no and setup moves on. You can run `/create-app-verifier` yourself any time. [Verify and ship](./06-verify-and-ship.md#create-a-project-verification-skill) covers it in depth.

If you're new to code-buddy, say yes. An agent that can check its own work keeps going until the check passes. An agent that can't hands every result back to you to check by hand. Of everything in this guide, the verification skill pays off the most.

Then setup offers once to generate a formal verification skill with [`/create-formal-verifier`](../../skills/create-formal-verifier/SKILL.md), unless the project already has one. Tests check the cases someone thought to write. A formal verification skill checks one key property of your code, such as "a job never runs twice at once", in every case within a stated scope. Say yes when your code has concurrency, retries, a state machine, or a parser, where a bug is costly and tests rarely reach the case that breaks. Otherwise say no, and run it later if that changes. [Verify and ship](./06-verify-and-ship.md#prove-a-property-with-a-formal-verification-skill) covers it.

After setup, start a new chat. The model rule applies to new sessions.

## Keep the cost in check

code-buddy spends extra tokens on subagents and review panels. That's the price of the rigor. To spend fewer:

- Rerun `/assign-agent-models` and pick a smaller reasoning budget or cheaper models. A strong model in the main chat with cheaper, faster models in the code roles is a good split.
- Set a role to `auto` or `inherit-parent` so it runs on the chat's own model.
- Shorten a panel list. Each entry runs one subagent.
- Keep small, obvious edits small. Say so in the prompt, and the agent skips the heavy steps a playbook would add.

## Run your first task

Pick something real but small, and describe it the way you'd describe it to a colleague:

```text
add a --json flag to this command. text output stays byte-identical. verify both.
```

Watch the todo list. Its first items are the matched playbook's steps copied in, the build-feature playbook for this prompt. After the read-only steps, the agent stops and shows an approval table: investigation summary, implementation direction, rationale, trade-off, impact scope, and verification plan. Approve it, and the agent opens the edit gate with `/code-buddy:unlock-code-edit` and implements. To skip the stop, say "never-block" or "묻지 말고 진행" in the prompt. Irreversible steps, such as a deploy, still wait for you.

From here you can type normal follow-ups. The rules apply on every turn, so you don't need to restart anything.

Next: [How work flows](./02-how-work-flows.md).
