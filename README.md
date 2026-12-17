# Code Buddy <sub>for software architects</sub>

> A Claude Code plugin: always-on rules, 22 work manuals, a build approval gate, a risky-command guard, approval-first git, and lesson memory

I'm not a genius, and I don't have an impressive résumé. What I'm good at is trying new tools firsthand and steadily applying them to my own projects. code-buddy collects only the features I actually needed from useful plugins I've used, plus my own development habits and rules. It is built from pstack's manuals and skills, Matt Pocock's interview skill, superpowers' brainstorming skill, and harness engineering ideas from oh-my-claudecode, among others.

**Fork it. Improve it. Make it yours.** Advice is always welcome.

Install it once and every repo gets the same development rules and safety rails. Unlike feature-heavy orchestration plugins, it keeps only what you actually use every day — **DRY · KISS · YAGNI**.

## Architecture

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/overview-dark.svg">
    <img src="docs/images/overview-light.svg" width="100%" alt="code-buddy architecture: session hooks inject RULES.md and lessons, the main thread matches a manual and spawns delegate-workers, PreToolUse guards check every edit and command against gate state, then changes reach the repo and GitHub">
  </picture>
</p>

Every task follows the same five steps:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/flow-dark.svg">
    <img src="docs/images/flow-light.svg" width="100%" alt="code-buddy flow: request, manual, approval gate, build, pull request">
  </picture>
</p>

## Install

```
/plugin marketplace add yeschan119/code-buddy
/plugin install code-buddy@code-buddy

# optional UI mods (Claude Code v2.1.287+)
/plugin install chat-sections@code-buddy    # /sections
/plugin install prompt-history@code-buddy   # /history
```

Requirements: `python3` (3.8+), `git`. No extra packages.

To ship it with a team repo, add the following to `.claude/settings.json`. Trusting the folder brings up the install prompt.

```json
{
  "extraKnownMarketplaces": {
    "code-buddy": { "source": { "source": "github", "repo": "yeschan119/code-buddy" } }
  },
  "enabledPlugins": {
    "code-buddy@code-buddy": true,
    "chat-sections@code-buddy": true,
    "prompt-history@code-buddy": true
  }
}
```

## UI mods

Two interface mods ship as separate plugins in the same marketplace (their state is keyed by plugin name, so each stays its own plugin). Sources live under [`mods/`](./mods).

| Command | Plugin | What it does |
|---|---|---|
| `/sections` | `chat-sections` | Keeps only questions and answers in the chat; tool runs and code edits move to their own panels. `show` · `hide` (close and stop auto-opening) · `run` / `edit` (move focus to that panel, Esc returns) · `on` / `off` (fold / show tool output in chat) |
| `/history` | `prompt-history` | Lists this session's prompts as buttons; pressing one shows that prompt's answer |

Mods run as your user with no sandbox. Check them with `claude plugin validate mods/<name>` before changing them.

## What's inside

| Type | Name | What it does |
|---|---|---|
| Rules | `rules/RULES.md` | Always-on rules: non-negotiables, work gate (approval before code), autonomy, principle index, verification, git & risky operations, subagents, reply style, manual index. Injected at session start |
| | `rules/WORKER.md` | Rules every subagent reads first (no questions, no commit/PR without the operator's approval) |
| | `rules/STYLE.md` | Naming, exception and logging standards. Not injected; read when designing or reviewing |
| Manuals | `manuals/*.md` | 22 step lists matched to the request (debug-with-proof, build-feature, …) — see [Manuals](#manuals-skills-and-principles) |
| Skills | `/code-buddy:break-ground` | Opens/locks the build approval gate: `on [minutes|run]` · `off` · `status`; with no argument, opens it and continues the session's work |
| | `/code-buddy:record-lessons` | Records user corrections in `.claude/lessons.md` (auto-injected next session) and proposes skill edits |
| | `/code-buddy:open-gate` | Turns the dangerous-command gate on/off: `on [minutes]` · `off` · `status`; with no argument, opens it and continues the session's work (user only) |
| | `/code-buddy:test-commit-gate` | Turns the test-file commit gate on/off: `on [minutes]` · `off` · `status`; with no argument, opens it and continues the session's work (user only) |
| | `/code-buddy:full-test` | Runs the repo's full test suite once. Typing it is the only way a full pytest run is allowed, and it lasts until your next prompt (user only) |
| | `/code-buddy:autopilot [task]` | Runs one task end to end without approvals for this session; with no task, runs the work in progress in this session; PR merge, pushing to the default branch and irreversible commands still stop. `/code-buddy:break-ground off` ends it (user only) |
| | `/code-buddy:toggle-statusline` | Turns the HUD statusline on/off: `branch` / `Model · 5h·day·wk usage · session · ctx%`. Backs up and restores the previous `statusLine` (user only) |
| | 35 more | Engineering skills — see [Manuals, skills and principles](#manuals-skills-and-principles) |
| Principles | `principles/*.md` | 23 decision rules. `RULES.md` lists when each applies, and Claude reads the file at that moment. Not skills: no slash command, no auto-invocation — see [Principles](#manuals-skills-and-principles) |
| Agents | `delegate-worker` · `comment-hunter` | Delegate for each manual step (code, verification, helpers) · read-only comment reviewer |
| Hooks | `session_start.py` | Injects rules, gate commands and project lessons |
| | `prompt_reminder.py` | On each prompt (slash commands get no reminder), reminds Claude to pick a manual and name it on the reply's first line, and turns on autopilot autonomy for `/code-buddy:autopilot <task>`, or a prompt ending with "묻지 말고 진행". Claude-only context; the user is asked nothing |
| | `bash_guard.py` | Blocks irreversible commands and pytest runs that name no tests, asks before test-file commits, enforces `gh pr create --base`, asks for confirmation on commit, push, PR, rm, sudo, package installs and migrations (a commit & pr / open-pr / drive-pr prompt approves its own commit, feature-branch push and PR) |
| | `build_gate.py` | Blocks edits to code files inside a git repo until approval (`.md`, `.claude/`, `docs/` excluded) |
| Statusline | `statusline.py` · `hud.py` | HUD renderer from Claude Code's statusline stdin (no token or network access) · `/code-buddy:toggle-statusline` on/off |

## How it works

**Build gate** — locked by default. Claude matches the request to a manual, runs its read-only steps, shows a one-page approval report, and opens the gate only after you approve. The command that opens the gate always triggers a confirmation prompt. For a simple fix, open it yourself with `/code-buddy:break-ground on 30` and lock it again with `/code-buddy:break-ground off` when done. Start the prompt with `/code-buddy:autopilot <task>`, or end it with "묻지 말고 진행", and the prompt hook lets code edits through for that one session (other sessions stay locked), so the task runs end to end: commit, a plain push to a feature branch, and PR creation stop asking as well, while PR merge, pushing to the default branch, other push forms, `sudo` and the other irreversible actions still stop. Mentioning the phrase anywhere else does not turn it on.

**Completion report** — when a task that changed code or config ends, Claude reports with a fixed table (manual · changed files · verification · impact scope · remaining risks). If verification did not run, the report is titled "Unverified". Commit, push and PR are asked for separately, after the table.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/guards-dark.svg">
    <img src="docs/images/guards-light.svg" width="100%" alt="code-buddy guards: every command passes bash_guard and build_gate and either runs, asks you, or is blocked">
  </picture>
</p>

**Block vs. confirm**

| Level | Command | How to allow |
|---|---|---|
| Block | `push --force`·`push +ref`, `reset --hard`, `clean`, `commit --amend`, `branch -D` and tag deletion, `checkout --`/`restore`, `rm -rf` (unless every target is an absolute path in a temp dir), `docker down -v`·`prune`, `DROP`/`TRUNCATE` (lowercase `truncate` only with `table`) | `/code-buddy:open-gate on [min]` |
| Block | `gh pr create` without `--base` | Specify `--base` |
| Block | `pytest` on the whole suite: no test file, test id, subfolder, `-k`/`-m` selection, `--lf` or `--testmon`. Autopilot does not skip it. Other test runners are not checked | Name the related test files, or type `/code-buddy:full-test` |
| Confirm · local | `git checkout/switch/stash/branch/pull/rebase/merge/reset…` (not `switch -c`/`checkout -b` or listing forms like `branch -a`, `remote -v`), `rm`, `chmod`, `chown` outside temp dirs, package installs, `docker up/down/stop/restart/build` | Approve in the prompt — skipped while the build gate is in run mode or autopilot is on |
| Confirm · ship | Test files (`test_*.py`, `*_test.py/go`, `*.test/spec.[jt]s(x)`, `tests/`) included in a commit | Approve in the prompt — skipped while `/code-buddy:test-commit-gate` or autopilot is on |
| Confirm · ship | `git commit`, `git push [-u] [-q] [remote] [branch]` to a feature branch (after a branch switch in the same command, only with the branch named), `gh pr create/close/reopen` | Approve in the prompt — skipped while autopilot is on |
| Confirm · always | `sudo`, `gh pr merge`, `git push` to the default branch, `gh repo`/`gh release` changes, `gh api` writes and GraphQL mutations, `docker rm/rmi/kill`, package publish, running migrations (`alembic`, `manage.py migrate`, `db:migrate`…; not `alembic current/check/history/heads`) | Approve in the confirmation prompt — never skipped |

Decisions are based on where a command **appears**. Text like `rm -rf` inside a commit message or heredoc body is not blocked just for being there.

**Gate state** is stored in `~/.claude/code-buddy/gates/`, not in the repo, and relocks automatically once it expires (default 15–30 min, max 480 min). So nothing is left behind in the repo. For an autonomous run, `/code-buddy:break-ground on run` keeps the build gate open with no expiry until `off` (build gate only). A autopilot prompt also writes `autonomy-<session>.unlock`, which applies to that one session; `/code-buddy:break-ground off` ends it.

**Lessons** accumulate in the project's `.claude/lessons.md`, and the latest 200 lines are injected each session. Commit this file to share it with your team.

## Manuals, skills and principles

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/library-dark.svg">
    <img src="docs/images/library-light.svg" width="100%" alt="code-buddy library: RULES.md routes to a manual, the manual calls skills, skills cite principles; example debug-with-proof calls test-first and review">
  </picture>
</p>

The manuals, skills, principles and agents are adapted from [pstack](https://github.com/cursor/plugins/tree/main/pstack) (MIT, Lauren Tan) and merged into code-buddy as one harness: its entry skill became the always-on `rules/RULES.md`, overlapping code-buddy pieces were replaced by its versions, git follows code-buddy's approval rules, and every skill was renamed to say what it does. Not included: the Cursor-only `automations/benny` pack and the bundled test suites of `check-tla-model` and `manuals/scripts/watch-pr`.

There is no mode to start: describe the task and Claude matches a manual. Model roles: `/code-buddy:assign-agent-models` (writes `~/.claude/rules/code-buddy-models.md`). Cursor names are mapped by [`docs/harness/claude-code.md`](./docs/harness/claude-code.md); guide: [`docs/guide/`](./docs/guide/README.md).

<details>
<summary>Manuals</summary>

| manual | for |
|---|---|
| [query](./manuals/query.md) | a read-only question. how does x work, why was y built this way, are we sure. |
| [debug-with-proof](./manuals/debug-with-proof.md) | reproduce a defect, root-cause it, and fix with runtime evidence. |
| [optimize](./manuals/optimize.md) | trace a measured slowness and improve it against a baseline. |
| [optimize-loop](./manuals/optimize-loop.md) | sustained, scientific improvement of one metric against a target, looping hypotheses with before/after measurement and one commit per accepted win. |
| [diagnose-live-symptom](./manuals/diagnose-live-symptom.md) | diagnose a live symptom (leak, idle-cpu spin, glitch) from instrumentation. |
| [diagnose-snapshot](./manuals/diagnose-snapshot.md) | diagnose a captured profiling artifact (cpuprofile, trace, spindump, heap snapshot). |
| [build-feature](./manuals/build-feature.md) | new or changed behavior, built from a named data shape. |
| [restructure](./manuals/restructure.md) | a behavior-preserving change to structure or shape. |
| [prototype](./manuals/prototype.md) | a throwaway sketch to make a design or behavioral decision cheaply, or to settle an empirical fork by observing it. |
| [pixel-match](./manuals/pixel-match.md) | pixel-exact ui equivalence between two implementations. |
| [write-skill](./manuals/write-skill.md) | writing or editing a SKILL.md. |
| [eval-prompt-change](./manuals/eval-prompt-change.md) | test how a skill or prompt change affects agent behavior, blinded. |
| [drive-pr](./manuals/drive-pr.md) | drive a pr or a stack to merge-ready: conflicts, review threads, ci. |
| [land-verified-stack](./manuals/land-verified-stack.md) | independently verify a green stack, then land the contiguous verified run bottom-up through github by default or origin when available. |
| [marathon](./manuals/marathon.md) | drive a long task to completion without stopping. |
| [auto-merge](./manuals/auto-merge.md) | run independent prs to merged with one owner per pr. a swarm verifies each code-ready head, and every later change to the patch gets a fresh check. |
| [auto-pr](./manuals/auto-pr.md) | auto-merge without the merge. build and verify prs for the operator to review and land, stacking a pr only on a pr it builds on. |
| [handover](./manuals/handover.md) | resume or take over a prior agent's in-flight work. |
| [checkpoint](./manuals/checkpoint.md) | suspend in-flight work cleanly so it can be resumed later. |
| [milestones](./manuals/milestones.md) | work that spans phases or stacked PRs. |
| [prune-worktrees](./manuals/prune-worktrees.md) | reclaim disk by pruning merged or abandoned worktrees and stale ios simulators, safety-gated. |
| [open-pr](./manuals/open-pr.md) | open a pr under code-buddy's git rules: approved commits with detailed messages in your language, base and commit list shown first. invoked at the end of every other manual. |

</details>

<details>
<summary>Skills</summary>

| skill | use it when |
|---|---|
| [`/code-buddy:guide-code-buddy`](./skills/guide-code-buddy/SKILL.md) | you're new to code-buddy, or unsure which skill, manual, or principle fits. finds out what you're trying to do, answers that part, and hands you a prompt to type. runs only when you type `/guide-code-buddy`. |
| [`/code-buddy:decision-tree-interview`](./skills/decision-tree-interview/SKILL.md) | the request leaves product or scope decisions open and you want to be interviewed before any design or code. asks round by round with a recommended option per question, looks up facts itself instead of asking you, and stops when every decision is settled and you confirm. the matched manual also runs it on its own when requirements are unclear. |
| [`/code-buddy:decision-tree-with-adr`](./skills/decision-tree-with-adr/SKILL.md) | you want what `/decision-tree-interview` does, plus the project's `GLOSSARY.md` and ADRs written as terms and decisions settle, via [`domain-modeling`](./skills/domain-modeling/SKILL.md). runs only when you type `/decision-tree-with-adr`. |
| [`/code-buddy:brainstorming`](./skills/brainstorming/SKILL.md) | you have a loose idea, not a request with known decision points, and want to talk it into a design: open questions first, then two or three approaches with trade-offs, playback as you go, and an approved design doc in `docs/specs/`. can open a local browser tab for mockups. runs only when you type `/brainstorming`. |
| [`/code-buddy:ui-preview`](./skills/ui-preview/SKILL.md) | you're changing a screen and want to see it first. puts mockups on a Claude Design canvas to pick from before the code edit, then before/after captures of the running app before the commit. small changes get only the second check. |
| [`/code-buddy:write-spec`](./skills/write-spec/SKILL.md) | the interview is done and you want it as a spec file: problem, solution, user stories, implementation and testing decisions, out of scope. no new questions. runs only when you type `/write-spec`. |
| [`/code-buddy:write-questionnaire`](./skills/write-questionnaire/SKILL.md) | a decision needs someone else's knowledge. asks you only who it goes to and what you need back, then writes a markdown questionnaire for them. runs only when you type `/write-questionnaire`. |
| [`/code-buddy:research`](./skills/research/SKILL.md) | a decision waits on outside facts. a background worker reads primary sources and saves cited findings as a markdown file in the repo. |
| [`/code-buddy:show-code-walkthrough`](./skills/show-code-walkthrough/SKILL.md) | you want a walkthrough of how a subsystem works. |
| [`/code-buddy:show-design-rationale`](./skills/show-design-rationale/SKILL.md) | you want to know why something was built this way. answers from the record, not the code: the commits and pr discussions that introduced it and each later change, and other sources when that trail is thin. cites what the authors wrote, marks its own inferences, and says what the record does not answer. |
| [`/code-buddy:restore-recent-context`](./skills/restore-recent-context/SKILL.md) | you're starting or resuming work and want your recent context on a topic rebuilt from your own chat history and the shared record, handed back as a tight current-state brief. |
| [`/code-buddy:catch-me-up`](./skills/catch-me-up/SKILL.md) | you want what changed in this chat since your last message, in plain words and small visuals, with every item waiting on you listed and decidable from the reply alone, even when that makes the reply long. |
| [`/code-buddy:trace-change-impact`](./skills/trace-change-impact/SKILL.md) | you have a small-looking change and want to know what else it could break, with the one fact it's safe because of proven by running code, not asserted. |
| [`/code-buddy:sketch-types-first`](./skills/sketch-types-first/SKILL.md) | you're about to write code that crosses a function boundary and want the caller's usage, types, and module shape settled first. |
| [`/code-buddy:bake-off`](./skills/bake-off/SKILL.md) | you want N parallel attempts at the same thing, then to grab the best parts of each. |
| [`/code-buddy:fan-out-workers`](./skills/fan-out-workers/SKILL.md) | you want N parallel workers across different slices or races, then one aggregated report. |
| [`/code-buddy:review`](./skills/review/SKILL.md) | you want a diff reviewed and don't want to pick how. routes by fixed rules: always `review-light`, plus `review-against-spec` when a spec exists, and `review-adversarially` instead of `review-light` for more than 10 files or 400 lines, risky areas (concurrency, money, auth, migrations, deletes), or when you ask for a heavy review. |
| [`/code-buddy:review-light`](./skills/review-light/SKILL.md) | you want a cheap review of a small change: two readers side by side, one for correctness bugs and broken callers, one for the repo's documented rules plus a code-smell baseline. reads code, runs no repros. |
| [`/code-buddy:review-adversarially`](./skills/review-adversarially/SKILL.md) | you have a diff and want subagents to try to break it, each from a different lens (inputs and edges, state and concurrency, contracts and callers, intent vs behavior), keeping only findings a run proves. |
| [`/code-buddy:review-against-spec`](./skills/review-against-spec/SKILL.md) | you built from a spec and want the diff checked against it: requirements missing or partial, behavior nobody asked for, and requirements implemented wrong, each quoting the spec line. reports only. runs only when you type `/review-against-spec`. |
| [`/code-buddy:capture-my-work`](./skills/capture-my-work/SKILL.md) | you want your own `-mode` skill, drafted from how you've actually worked. |
| [`/code-buddy:assign-agent-models`](./skills/assign-agent-models/SKILL.md) | you want to pick which models code-buddy uses per role. detects your models and writes a config rule. |
| [`/code-buddy:record-lessons`](./skills/record-lessons/SKILL.md) | a long task landed and you want the recipe captured as a skill edit. |
| [`/code-buddy:build-guardrails`](./skills/build-guardrails/SKILL.md) | you keep correcting agents for the same mistakes. mines history for mistake classes, fixes each at the highest level that works (architecture, then types, lint, and ci, then tests, with docs last), and keeps a table pairing each rule with what enforces it. |
| [`/code-buddy:explain`](./skills/explain/SKILL.md) | you want to actually understand a change or subsystem, not just have it summarized. asks your level first (junior, mid, senior) unless you name it, then runs how + why and weaves one plain explanation at that level, built up diagram by diagram. also runs on "설명해". |
| [`/code-buddy:test-first`](./skills/test-first/SKILL.md) | you're fixing a bug and there's a cheap local test path. write the failing test first, then the fix. |
| [`/code-buddy:benchmark-list`](./skills/benchmark-list/SKILL.md) | you ran a benchmark or measured a speedup or regression. vets the number (limiter, tuning, errors, repeat runs, end-to-end relevance) before you report or act on it. |
| [`/code-buddy:purge-comments`](./skills/purge-comments/SKILL.md) | strip comments before review; spawns Comment Hunter, fixes accepted findings, offers encodings for claimed constraints. |
| [`/code-buddy:plan-large-change`](./skills/plan-large-change/SKILL.md) | no bundled manual fits. designs a rigorous, auditable manual for the task. |
| [`/code-buddy:log-decisions`](./skills/log-decisions/SKILL.md) | you want a reviewable decision trail. logs decisions to a tsv you can commit. |
| [`/code-buddy:build-app-verifier`](./skills/build-app-verifier/SKILL.md) | your project has no scripted way to prove app behavior. generates a project-local verify skill with a feature map, for any language or platform. |
| [`/code-buddy:sync-app-verifier`](./skills/sync-app-verifier/SKILL.md) | your verify skill's feature map has drifted from the app. source wave + one live pass, at most one PR of proven corrections. |
| [`/code-buddy:build-tla-verifier`](./skills/build-tla-verifier/SKILL.md) | tests can't reach the case that breaks a race, retry, state machine, parser, or unsafe code. verifies one property with the tool that fits and generates a project-local skill to recheck it on every change. |
| [`/code-buddy:check-tla-model`](./skills/check-tla-model/SKILL.md) | someone who owns the behavior needs to see it, not read a spec. checks a tla+ model, draws what the user sees as a mermaid statechart, marks each state that breaks a rule, and gives the shortest path to each one. |
| [`/code-buddy:lint-prose`](./skills/lint-prose/SKILL.md) | you're cleaning up writing. removes AI tells. |
| [`/code-buddy:write-technical-docs`](./skills/write-technical-docs/SKILL.md) | layered doc standard (Diátaxis + Google developer style + STE + Global English) for docs, RFCs, readmes, PR descriptions, commit messages. |

</details>

<details>
<summary>Principles</summary>

| principle | group | rule |
|---|---|---|
| [smallest-change](./principles/smallest-change.md) | core | Bias toward deletion and the smallest change that solves the problem. |
| [types-before-logic](./principles/types-before-logic.md) | core | Apply before writing logic: choosing core types and data structures, sequencing scaffold-vs-feature work, asking what concurrent actors share. Get the data structures right, then make illegal states unrepresentable: brand primitives, parse at boundaries, exhaust variants. TypeScript rules in its `references/typescript.md`. |
| [integrate-not-bolt-on](./principles/integrate-not-bolt-on.md) | core | Redesign as if the requirement had been a foundational assumption from day one, instead of bolting it on. |
| [test-the-premise](./principles/test-the-premise.md) | core | Apply when two or more fixes that share one premise have failed the same gate. Write the premise down and test it directly before you write another fix that assumes it. |
| [delete-before-adding](./principles/delete-before-adding.md) | core | Remove dead weight, redundant validators, and stub references first, then build on the simpler base. |
| [reduce-reader-load](./principles/reduce-reader-load.md) | core | Count layers between question and answer, and hidden state in the reader's head; collapse one-caller wrappers and shrink mutable scope. |
| [converge-to-target](./principles/converge-to-target.md) | core | Apply during planned rewrites and migrations with explicit phase boundaries. Converge on the target architecture; don't preserve smooth intermediate states with throwaway compatibility code. |
| [user-delight-first](./principles/user-delight-first.md) | core | Choose user delight over implementation convenience; ship fewer polished features over more rough ones. |
| [prototype-alternatives](./principles/prototype-alternatives.md) | core | Build 2-3 competing prototypes and compare side by side before committing. |
| [automate-over-manual](./principles/automate-over-manual.md) | core | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses, checks. Build the tool that does it or proves it (codemod, script, generator, or a skill your subagents follow) instead of working by hand. The tool is the artifact a reviewer can rerun. |
| [encode-domain-structure](./principles/encode-domain-structure.md) | architecture | Encode the domain in a structure instead of scattered conditionals. |
| [guard-at-boundaries](./principles/guard-at-boundaries.md) | architecture | Concentrate guards at system boundaries (CLI, config, network, external APIs); trust internal types and keep business logic in pure functions. |
| [idempotent-operations](./principles/idempotent-operations.md) | architecture | Converge to the same end state regardless of partial prior runs. |
| [migrate-then-delete-legacy](./principles/migrate-then-delete-legacy.md) | architecture | Migrate callers and delete the old API in the same wave instead of preserving compatibility layers. |
| [split-shared-state](./principles/split-shared-state.md) | architecture | Eliminate the sharing first; serialize structurally only when one shared writer is a real invariant. |
| [prove-on-real-artifact](./principles/prove-on-real-artifact.md) | verification | Apply after completing a task, before declaring done. Verify against the real artifact (run the feature, read the actual value, inspect the diff), not a proxy, self-report, or 'it compiles.'. |
| [fix-root-cause](./principles/fix-root-cause.md) | verification | Trace each symptom back to the first place the system went wrong and fix it there. A guard is a fix only when the state it handles is legitimate. |
| [verify-in-small-units](./principles/verify-in-small-units.md) | verification | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how you stack commits and PRs. Break work into small units that each end in a verifiable state, check each before the next, and order delivery so the sequence proves itself to a reviewer. |
| [test-observable-behavior](./principles/test-observable-behavior.md) | verification | Apply when you write, change, or keep a test. Assert what the code's users can observe, so the test fails when that behavior breaks and keeps passing when only the internals change. |
| [vet-measurements](./principles/vet-measurements.md) | verification | Apply before you trust, report, or act on a number you measured: a speedup, a regression, a throughput, a latency, or an eval result. Find what limits it, and rule out that it measured something other than the work you think. |
| [offload-bulk-context](./principles/offload-bulk-context.md) | delegation | Route bulk to subagents; keep summaries in the main thread, not raw payloads. |
| [proceed-on-reversible](./principles/proceed-on-reversible.md) | delegation | Proceed, present the result, let the human course-correct after the fact; reserve confirmation for irreversible actions. |
| [enforce-lessons-in-code](./principles/enforce-lessons-in-code.md) | meta | Encode the rule as a lint, metadata flag, runtime check, or script instead of more text. |

</details>

Agents: `code-buddy:delegate-worker` (delegate for manual steps; reads `rules/RULES.md` and `rules/WORKER.md` first) · `code-buddy:comment-hunter` (read-only comment reviewer, used by `/code-buddy:purge-comments`).

## Session cost

| Item | Tokens | Measurement |
|---|---|---|
| Fixed per session | ~8,800 (estimate, 0.2.0 not re-measured) | Sum of the two rows below; before pstack was added, `claude -p` measured ~2,200 (27,283 → 29,463) |
| └ Skill & agent list | ~5,600 | `claude --plugin-dir . plugin details code-buddy` (0.1.5; was ~1,060 before pstack) |
| └ Rule injection (SessionStart) | ~3,200 (estimate from 12.9 KB) | Only `RULES.md` is injected (it now holds the manual and principle index); agents read `STYLE.md` when needed. Grows by the size of `.claude/lessons.md` if present |
| Per prompt (UserPromptSubmit) | ~80 (estimate) | The manual reminder from `prompt_reminder.py`; skipped for slash commands |
| Per invocation | 40 ~ 5,300 | Per skill/agent (see `plugin details`) |

## Release

The version lives in two places, `plugin.json` and `marketplace.json`, and they must match.

1. Bump `version` in both files together, then commit and push (if the version is unchanged, installs won't see an update)
2. `claude plugin validate .`
3. Check with `claude plugin tag . --dry-run`, then `claude plugin tag . --push` — this is rejected if the two versions differ
4. On the installed side: `/plugin marketplace update code-buddy` → `/plugin update code-buddy@code-buddy` → restart

Tags are named `code-buddy--v<version>`.

## Disabling

To disable it in a single repo, add `"enabledPlugins": { "code-buddy@code-buddy": false }` to `.claude/settings.json`. To remove it completely, run `/plugin uninstall code-buddy@code-buddy`.

## Recommended skills

External skills that pair well with Claude. Each is installed separately; after installing, restart Claude Code or run `/reload-plugins`.

<details>
<summary><b>find-skills</b> — find and install the skills you need</summary>

Ask something like "is there a skill that does X?" and it searches the public skill directory ([skills.sh](https://skills.sh)), shows candidates, and installs the one you pick. Uses the Skills CLI (`npx skills`) under the hood.

- Repo: [vercel-labs/skills](https://github.com/vercel-labs/skills)
- Install:
  ```
  npx skills add vercel-labs/skills --skill find-skills
  ```
- Usage:
  - Ask Claude things like "find me a skill for handling PDFs" or "is there a skill for X".
  - Directly: `npx skills find <query>` to search · `npx skills add <owner/repo>` to install · `npx skills update` to update
  - Installs into the current project by default; add `-g` to install for your whole user account. For unfamiliar skills, review the contents first and install at project scope.

</details>

<details>
<summary><b>claude-mem</b> — memory across sessions</summary>

While you work, a separate agent records observations, and at the start of the next session a summary index is injected. Details are searched and loaded only when needed, saving tokens. Memory is stored locally in `~/.claude-mem`.

- Repo: [thedotmack/claude-mem](https://github.com/thedotmack/claude-mem)
- Install (inside Claude Code):
  ```
  /plugin marketplace add thedotmack/claude-mem
  /plugin install claude-mem
  ```
  Or from the terminal: `npx claude-mem install`. Don't use `npm install -g claude-mem` — it installs only the library and doesn't register the hooks.
- Usage:
  - After installing, just work as usual; records build up automatically and memory is injected from the next session in the same project.
  - Ask something like "how did we fix that auth bug last time?" and the `mem-search` skill finds past records.
  - Browse records, sessions and settings at `/viewer` on the worker address printed at startup.
  - Installation asks you to log in and choose a memory provider (paid observer trial, your own API key, or an Anthropic plan). Anonymous usage telemetry is on by default; turn it off with `npx claude-mem telemetry disable`.
  - code-buddy's `/code-buddy:record-lessons` explicitly records only lessons from user corrections, while claude-mem automatically records all of your work.

</details>

<details>
<summary><b>impeccable</b> — commands for polishing UI design</summary>

A design skill that helps avoid the generic look typical of AI-generated screens. Works best when you point it at an existing page or component to fix. Includes 24 commands and a design-check hook that runs automatically when UI files are edited.

- Repo: [pbakaus/impeccable](https://github.com/pbakaus/impeccable) · Docs: [impeccable.style/docs](https://impeccable.style/docs)
- Install:
  ```
  npx impeccable install
  ```
  The installer asks for project or global scope and whether to install the design hook. To add it as a plugin, run `/plugin marketplace add pbakaus/impeccable` and install from `/plugin`. Update with `npx impeccable update`.
- Usage:
  - Once per project, run `/impeccable init` → generates `PRODUCT.md`. To capture an existing design in `DESIGN.md`, use `/impeccable document`.
  - Format: `/impeccable <command> <target>`, e.g. `/impeccable critique the pricing cards`, `/impeccable polish settings`
  - Common commands: `critique` (UX score review) · `audit` (technical quality report) · `polish` (pre-launch finishing) · `bolder`/`quieter` (adjust intensity) · `harden` (errors, overflow, edge cases)
  - Enter just `/impeccable` for the full command list. Run `npx impeccable detect src/` from the CLI to check in CI as well.

</details>

<details>
<summary><b>frontend-design</b> — build new screens with character</summary>

An official Anthropic skill. When you build a new page or component, it has Claude settle on a design direction first (tone, typography, color, layout), producing polished production code instead of generic default designs.

- Repo: [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official)
- Install:
  ```
  /plugin install frontend-design@claude-plugins-official
  ```
- Usage:
  - No need to invoke it; it applies automatically when you ask for a frontend screen. E.g. "Build a SaaS landing page. Minimal and premium in tone."
  - Results improve when you also mention the mood, target users and constraints (framework, accessibility).
  - Use frontend-design for new screens and impeccable for polishing existing ones, so they don't overlap.

</details>

## Plugin commands

Use `claude plugin …` in the terminal and `/plugin …` inside Claude Code. Day to day, five are enough: `list`, `install`, `marketplace update`, `update`, `disable`.

<details>
<summary><b>For users — install & manage</b></summary>

| Command | What it does |
|---|---|
| `claude plugin list` | Installed plugins with version, scope, and enabled state |
| `claude plugin install <name>@<market>` (`i`) | Install. Scope via `-s user\|project\|local` |
| `claude plugin update <name>@<market>` | Update to the latest version. Takes effect after restart |
| `claude plugin uninstall <name>@<market>` (`remove`) | Remove |
| `claude plugin enable <name>` / `disable <name>` | Enable / disable (without removing) |
| `claude plugin configure <name>` | View and set plugin options |
| `claude plugin prune` (`autoremove`) | Clean up auto-installed dependencies no longer needed |
| `claude plugin restore-set-aside <name>` | Restore options/secrets set aside when an organization changes a marketplace source |

</details>

<details>
<summary><b>Marketplaces</b></summary>

| Command | What it does |
|---|---|
| `claude plugin marketplace add <source>` | Register. Source is a GitHub `owner/repo`, URL, or local path |
| `claude plugin marketplace list` | List registered marketplaces |
| `claude plugin marketplace update [name]` | Refresh catalogs. Omit the name to refresh all |
| `claude plugin marketplace remove <name>` (`rm`) | Unregister |

</details>

<details>
<summary><b>For developers — build & publish</b></summary>

| Command | What it does |
|---|---|
| `claude plugin init <name>` (`new`) | Scaffold a new plugin in `~/.claude/skills/<name>/` |
| `claude plugin validate <path>` | Validate `plugin.json`, marketplace, skill and agent formats |
| `claude plugin details <name>` | Component list and estimated token cost (excludes hook injections) |
| `claude plugin eval [target]` | Score plugin behavior against `evals/` cases |
| `claude plugin tag [path]` | Create a `<name>--v<version>` release tag. `--dry-run`·`--push` |
| `claude plugin test [folder]` | Run mod tests |
| `claude --plugin-dir <path>` | Load and run a plugin under development once, without installing |

</details>

<details>
<summary><b>Inside Claude Code — <code>/plugin</code></b></summary>

| Command | What it does |
|---|---|
| `/plugin` | Plugin management screen (browse, install, enable, disable) |
| `/plugin marketplace add <source>` | Register a marketplace |
| `/plugin install <name>@<market>` | Install |
| `/plugin marketplace update <name>` → `/plugin update <name>@<market>` | Update sequence |
| `/plugin uninstall <name>@<market>` | Remove |
| `/context` | See how much of the current session context plugins and others take up |

</details>

## License

MIT © 2026 yeschan (Hanyang Univ, Pennsylvania State Univ)
