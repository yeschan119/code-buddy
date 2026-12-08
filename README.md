# Code Buddy <sub>for software architects</sub>

> A Claude Code plugin: always-on rules, 22 work manuals, a build approval gate, a risky-command guard, approval-first git, and lesson memory

Install it once and every repo gets the same development rules and safety rails. Unlike feature-heavy orchestration plugins, it keeps only what you actually use every day — **DRY · KISS · YAGNI**.

## Architecture

```mermaid
flowchart TD
  S([Session start]) --> H0["SessionStart · session_start.py<br/>injects RULES.md + lessons.md"]
  U([User prompt]) --> H1["UserPromptSubmit · prompt_reminder.py<br/>reminds Claude to pick a manual"]
  H0 --> C[Claude main thread]
  H1 --> C
  C --> M[Match one of 22 manuals]
  M --> R["Read-only steps<br/>trace · investigate · design"]
  R --> A[One-page approval report]
  A -->|user approves| G["build<br/>build gate open"]
  G --> W["delegate-worker<br/>code · verification"]
  W --> D[Completion report]
  D -->|user approves| P["commit · push · PR<br/>open-pr manual"]

  subgraph Guards[PreToolUse hooks]
    DG["build_gate.py<br/>blocks code edits until approval"]
    BG["bash_guard.py<br/>blocks irreversible commands<br/>confirms git · rm · sudo"]
  end
  W -.checked by.-> DG
  P -.checked by.-> BG
  BG -.unlock.-> UR["/danger · /testfile<br/>gate commands, user only"]

  subgraph Assets[Plugin contents]
    RU["rules/<br/>RULES · WORKER · STYLE"]
    MA[manuals/ 22]
    SK["skills/ 37 + principles 24"]
    AG["agents/<br/>delegate-worker · comment-hunter"]
  end
```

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
| Manuals | `manuals/*.md` | 22 step lists matched to the request (fix-bug-with-evidence, build-feature, …) — see [Manuals](#manuals-skills-and-principles) |
| Skills | `/code-buddy:build` | Opens/locks the build approval gate: `on [minutes|run]` · `off` · `status` |
| | `/code-buddy:learn-from-session` | Records user corrections in `.claude/lessons.md` (auto-injected next session) and proposes skill edits |
| | `/code-buddy:danger` | Turns the dangerous-command gate on/off: `on [minutes]` · `off` · `status` (user only) |
| | `/code-buddy:testfile` | Turns the test-file commit gate on/off: `on [minutes]` · `off` · `status` (user only) |
| | `/code-buddy:never-block <task>` | Runs one task end to end without approvals for this session; PR merge, pushing to the default branch and irreversible commands still stop. `/code-buddy:build off` ends it (user only) |
| | `/code-buddy:toggle-statusline` | Turns the HUD statusline on/off: `branch` / `Model · 5h·day·wk usage · session · ctx%`. Backs up and restores the previous `statusLine` (user only) |
| | 67 more | Engineering skills and 24 principles — see [Manuals, skills and principles](#manuals-skills-and-principles) |
| Agents | `delegate-worker` · `comment-hunter` | Delegate for each manual step (code, verification, helpers) · read-only comment reviewer |
| Hooks | `session_start.py` | Injects rules, gate commands and project lessons |
| | `prompt_reminder.py` | On each prompt (slash commands get no reminder), reminds Claude to pick a manual and name it on the reply's first line, and turns on never-block autonomy for `/code-buddy:never-block <task>`, or a prompt ending with "묻지 말고 진행". Claude-only context; the user is asked nothing |
| | `bash_guard.py` | Blocks irreversible commands, asks before test-file commits, enforces `gh pr create --base`, asks for confirmation on commit, push, PR, rm, sudo, package installs and migrations |
| | `build_gate.py` | Blocks edits to code files inside a git repo until approval (`.md`, `.claude/`, `docs/` excluded) |
| Statusline | `statusline.py` · `hud.py` | HUD renderer from Claude Code's statusline stdin (no token or network access) · `/code-buddy:toggle-statusline` on/off |

## How it works

**Build gate** — locked by default. Claude matches the request to a manual, runs its read-only steps, shows a one-page approval report, and opens the gate only after you approve. The command that opens the gate always triggers a confirmation prompt. For a simple fix, open it yourself with `/code-buddy:build on 30` and lock it again with `/code-buddy:build off` when done. Start the prompt with `/code-buddy:never-block <task>`, or end it with "묻지 말고 진행", and the prompt hook lets code edits through for that one session (other sessions stay locked), so the task runs end to end: commit, a plain push to a feature branch, and PR creation stop asking as well, while PR merge, pushing to the default branch, other push forms, `sudo` and the other irreversible actions still stop. Mentioning the phrase anywhere else does not turn it on.

**Completion report** — when a task that changed code or config ends, Claude reports with a fixed table (manual · changed files · verification · impact scope · remaining risks). If verification did not run, the report is titled "Unverified". Commit, push and PR are asked for separately, after the table.

**Block vs. confirm**

| Level | Command | How to allow |
|---|---|---|
| Block | `push --force`·`push +ref`, `reset --hard`, `clean`, `commit --amend`, `branch -D` and tag deletion, `checkout --`/`restore`, `rm -rf`, `docker down -v`·`prune`, `DROP`/`TRUNCATE` | `/code-buddy:danger on [min]` |
| Block | `gh pr create` without `--base` | Specify `--base` |
| Confirm · local | `git checkout/switch/stash/branch/pull/rebase/merge/reset…` (not `switch -c`/`checkout -b` or listing forms like `branch -a`, `remote -v`), `rm`, `chmod`, `chown` outside temp dirs, package installs, `docker up/down/stop/restart/build` | Approve in the prompt — skipped while the build gate is in run mode or never-block is on |
| Confirm · ship | Test files (`test_*.py`, `*_test.py/go`, `*.test/spec.[jt]s(x)`, `tests/`) included in a commit | Approve in the prompt — skipped while `/code-buddy:testfile` or never-block is on |
| Confirm · ship | `git commit`, `git push [-u] [remote] [branch]` to a feature branch, `gh pr create/close/reopen` | Approve in the prompt — skipped while never-block is on |
| Confirm · always | `sudo`, `gh pr merge`, `git push` to the default branch, `gh repo`/`gh release` changes, `gh api` writes and GraphQL mutations, `docker rm/rmi/kill`, package publish, running migrations (`alembic`, `manage.py migrate`, `db:migrate`…) | Approve in the confirmation prompt — never skipped |

Decisions are based on where a command **appears**. Text like `rm -rf` inside a commit message or heredoc body is not blocked just for being there.

**Gate state** is stored in `~/.claude/code-buddy/gates/`, not in the repo, and relocks automatically once it expires (default 15–30 min, max 480 min). So nothing is left behind in the repo. For an autonomous run, `/code-buddy:build on run` keeps the build gate open with no expiry until `off` (build gate only). A never-block prompt also writes `autonomy-<session>.unlock`, which applies to that one session; `/code-buddy:build off` ends it.

**Lessons** accumulate in the project's `.claude/lessons.md`, and the latest 200 lines are injected each session. Commit this file to share it with your team.

## Manuals, skills and principles

The manuals, skills, principles and agents are adapted from [pstack](https://github.com/cursor/plugins/tree/main/pstack) (MIT, Lauren Tan) and merged into code-buddy as one harness: its entry skill became the always-on `rules/RULES.md`, overlapping code-buddy pieces were replaced by its versions, git follows code-buddy's approval rules, and every skill was renamed to say what it does. Not included: the Cursor-only `automations/benny` pack and the bundled test suites of `model-check-states` and `manuals/scripts/watch-pr`.

There is no mode to start: describe the task and Claude matches a manual. Model roles: `/code-buddy:assign-agent-models` (writes `~/.claude/rules/code-buddy-models.md`). Cursor names are mapped by [`docs/harness/claude-code.md`](./docs/harness/claude-code.md); guide: [`docs/guide/`](./docs/guide/README.md).

<details>
<summary>Manuals</summary>

| manual | for |
|---|---|
| [answer-read-only](./manuals/answer-read-only.md) | a read-only question. how does x work, why was y built this way, are we sure. |
| [fix-bug-with-evidence](./manuals/fix-bug-with-evidence.md) | reproduce a defect, root-cause it, and fix with runtime evidence. |
| [fix-slowness](./manuals/fix-slowness.md) | trace a measured slowness and improve it against a baseline. |
| [improve-metric-loop](./manuals/improve-metric-loop.md) | sustained, scientific improvement of one metric against a target, looping hypotheses with before/after measurement and one commit per accepted win. |
| [diagnose-live-symptom](./manuals/diagnose-live-symptom.md) | diagnose a live symptom (leak, idle-cpu spin, glitch) from instrumentation. |
| [diagnose-profile-artifact](./manuals/diagnose-profile-artifact.md) | diagnose a captured profiling artifact (cpuprofile, trace, spindump, heap snapshot). |
| [build-feature](./manuals/build-feature.md) | new or changed behavior, built from a named data shape. |
| [restructure-keep-behavior](./manuals/restructure-keep-behavior.md) | a behavior-preserving change to structure or shape. |
| [prototype-to-decide](./manuals/prototype-to-decide.md) | a throwaway sketch to make a design or behavioral decision cheaply, or to settle an empirical fork by observing it. |
| [match-ui-pixels](./manuals/match-ui-pixels.md) | pixel-exact ui equivalence between two implementations. |
| [write-skill](./manuals/write-skill.md) | writing or editing a SKILL.md. |
| [eval-prompt-change](./manuals/eval-prompt-change.md) | test how a skill or prompt change affects agent behavior, blinded. |
| [drive-pr-to-ready](./manuals/drive-pr-to-ready.md) | drive a pr or a stack to merge-ready: conflicts, review threads, ci. |
| [land-verified-stack](./manuals/land-verified-stack.md) | independently verify a green stack, then land the contiguous verified run bottom-up through github by default or origin when available. |
| [run-until-done](./manuals/run-until-done.md) | drive a long task to completion without stopping. |
| [autopilot-merge](./manuals/autopilot-merge.md) | run independent prs to merged with one owner per pr. a swarm verifies each code-ready head, and every later change to the patch gets a fresh check. |
| [autopilot-stack-prs](./manuals/autopilot-stack-prs.md) | autopilot-full without the merge. build and verify prs for the operator to review and land, stacking a pr only on a pr it builds on. |
| [resume-prior-work](./manuals/resume-prior-work.md) | resume or take over a prior agent's in-flight work. |
| [pause-work-safely](./manuals/pause-work-safely.md) | suspend in-flight work cleanly so it can be resumed later. |
| [plan-phases](./manuals/plan-phases.md) | work that spans phases or stacked PRs. |
| [prune-worktrees](./manuals/prune-worktrees.md) | reclaim disk by pruning merged or abandoned worktrees and stale ios simulators, safety-gated. |
| [open-pr](./manuals/open-pr.md) | open a pr under code-buddy's git rules: approved commits with detailed messages in your language, base and commit list shown first. invoked at the end of every other manual. |

</details>

<details>
<summary>Skills</summary>

| skill | use it when |
|---|---|
| [`/code-buddy:guide-code-buddy`](./skills/guide-code-buddy/SKILL.md) | you're new to code-buddy, or unsure which skill, manual, or principle fits. finds out what you're trying to do, answers that part, and hands you a prompt to type. runs only when you type `/guide-code-buddy`. |
| [`/code-buddy:restate-user-goal`](./skills/restate-user-goal/SKILL.md) | you want the agent to play back your goal and the problem before it starts. runs only when you type `/restate-user-goal`. |
| [`/code-buddy:grill-me`](./skills/grill-me/SKILL.md) | the request leaves product or scope decisions open and you want to be interviewed before any design or code. asks round by round with a recommended option per question, looks up facts itself instead of asking you, and stops when every decision is settled and you confirm. runs only when you type `/grill-me`; the matched manual runs [`grilling`](./skills/grilling/SKILL.md) on its own when requirements are unclear. |
| [`/code-buddy:grill-with-docs`](./skills/grill-with-docs/SKILL.md) | you want the `/grill-me` interview, plus the project's `GLOSSARY.md` and ADRs written as terms and decisions settle, via [`domain-modeling`](./skills/domain-modeling/SKILL.md). runs only when you type `/grill-with-docs`. |
| [`/code-buddy:to-spec`](./skills/to-spec/SKILL.md) | the interview is done and you want it as a spec file: problem, solution, user stories, implementation and testing decisions, out of scope. no new questions. runs only when you type `/to-spec`. |
| [`/code-buddy:to-questionnaire`](./skills/to-questionnaire/SKILL.md) | a decision needs someone else's knowledge. asks you only who it goes to and what you need back, then writes a markdown questionnaire for them. runs only when you type `/to-questionnaire`. |
| [`/code-buddy:research`](./skills/research/SKILL.md) | a decision waits on outside facts. a background worker reads primary sources and saves cited findings as a markdown file in the repo. |
| [`/code-buddy:deepen-task-prompt`](./skills/deepen-task-prompt/SKILL.md) | you want a prompt made deeper, not bigger, before you send it: what a top professional would do that you didn't ask for, the raw material they'd start from, their methods and tools, and an outside check that the result is right. hands back the rewritten prompt, which asks the agent to prototype any choice an experiment can settle and leaves product and preference choices to you. doesn't do the task. runs only when you type `/deepen-task-prompt`. |
| [`/code-buddy:name-the-concept`](./skills/name-the-concept/SKILL.md) | you can't name what you're building, so you can't ask an agent for it clearly. starts from your files and your own words. if they could describe more than one problem, it lists the two or three it could be, with the sign that tells each apart, and picks the likeliest. then it gives 8 to 12 expert terms ranked by how much they'd change what you build, each tied to the part of your description it names and to a real project whose link it checked. borrows terms from 2 or 3 neighboring fields that solved the same problem under other names, says where each analogy breaks, then rewrites your description with the new words. runs only when you type `/name-the-concept`. |
| [`/code-buddy:explain-how-it-works`](./skills/explain-how-it-works/SKILL.md) | you want a walkthrough of how a subsystem works. |
| [`/code-buddy:explain-why-it-is`](./skills/explain-why-it-is/SKILL.md) | you want to know why something was built this way. answers from the record, not the code: the commits and pr discussions that introduced it and each later change, and other sources when that trail is thin. cites what the authors wrote, marks its own inferences, and says what the record does not answer. |
| [`/code-buddy:restore-recent-context`](./skills/restore-recent-context/SKILL.md) | you're starting or resuming work and want your recent context on a topic rebuilt from your own chat history and the shared record, handed back as a tight current-state brief. |
| [`/code-buddy:catch-me-up`](./skills/catch-me-up/SKILL.md) | you want what changed in this chat since your last message, in plain words and small visuals, with every item waiting on you listed and decidable from the reply alone, even when that makes the reply long. |
| [`/code-buddy:catch-me-up-video`](./skills/catch-me-up-video/SKILL.md) | you want the `/catch-me-up` catch-up as a short subtitled video of slides, with the calls waiting on you as text under it. |
| [`/code-buddy:trace-change-impact`](./skills/trace-change-impact/SKILL.md) | you have a small-looking change and want to know what else it could break, with the one fact it's safe because of proven by running code, not asserted. |
| [`/code-buddy:sketch-types-first`](./skills/sketch-types-first/SKILL.md) | you're about to write code that crosses a function boundary and want the caller's usage, types, and module shape settled first. |
| [`/code-buddy:compete-parallel-drafts`](./skills/compete-parallel-drafts/SKILL.md) | you want N parallel attempts at the same thing, then to grab the best parts of each. |
| [`/code-buddy:fan-out-workers`](./skills/fan-out-workers/SKILL.md) | you want N parallel workers across different slices or races, then one aggregated report. |
| [`/code-buddy:review`](./skills/review/SKILL.md) | you want a diff reviewed and don't want to pick how. routes by fixed rules: always `review-light`, plus `review-against-spec` when a spec exists, and `review-adversarially` instead of `review-light` for more than 10 files or 400 lines, risky areas (concurrency, money, auth, migrations, deletes), or when you ask for a heavy review. |
| [`/code-buddy:review-light`](./skills/review-light/SKILL.md) | you want a cheap review of a small change: two readers side by side, one for correctness bugs and broken callers, one for the repo's documented rules plus a code-smell baseline. reads code, runs no repros. |
| [`/code-buddy:review-adversarially`](./skills/review-adversarially/SKILL.md) | you have a diff and want subagents to try to break it, each from a different lens (inputs and edges, state and concurrency, contracts and callers, intent vs behavior), keeping only findings a run proves. |
| [`/code-buddy:review-against-spec`](./skills/review-against-spec/SKILL.md) | you built from a spec and want the diff checked against it: requirements missing or partial, behavior nobody asked for, and requirements implemented wrong, each quoting the spec line. reports only. runs only when you type `/review-against-spec`. |
| [`/code-buddy:capture-my-workstyle`](./skills/capture-my-workstyle/SKILL.md) | you want your own `-mode` skill, drafted from how you've actually worked. |
| [`/code-buddy:build-bot-webhook-ui`](./skills/build-bot-webhook-ui/SKILL.md) | you want a page or dashboard whose buttons wake a Grok Bot over a webhook, including the sender-key handoff and Tailscale. |
| [`/code-buddy:assign-agent-models`](./skills/assign-agent-models/SKILL.md) | you want to pick which models code-buddy uses per role. detects your models and writes a config rule. |
| [`/code-buddy:learn-from-session`](./skills/learn-from-session/SKILL.md) | a long task landed and you want the recipe captured as a skill edit. |
| [`/code-buddy:prevent-repeat-mistakes`](./skills/prevent-repeat-mistakes/SKILL.md) | you keep correcting agents for the same mistakes. mines history for mistake classes, fixes each at the highest level that works (architecture, then types, lint, and ci, then tests, with docs last), and keeps a table pairing each rule with what enforces it. |
| [`/code-buddy:explain`](./skills/explain/SKILL.md) | you want to actually understand a change or subsystem, not just have it summarized. asks your level first (junior, mid, senior) unless you name it, then runs how + why and weaves one plain explanation at that level, built up diagram by diagram. also runs on "설명해". |
| [`/code-buddy:test-first`](./skills/test-first/SKILL.md) | you're fixing a bug and there's a cheap local test path. write the failing test first, then the fix. |
| [`/code-buddy:benchmark-list`](./skills/benchmark-list/SKILL.md) | you ran a benchmark or measured a speedup or regression. vets the number (limiter, tuning, errors, repeat runs, end-to-end relevance) before you report or act on it. |
| [`/code-buddy:purge-comments`](./skills/purge-comments/SKILL.md) | strip comments before review; spawns Comment Hunter, fixes accepted findings, offers encodings for claimed constraints. |
| [`/code-buddy:apply-typescript-rules`](./skills/apply-typescript-rules/SKILL.md) | you're reading or editing typescript. grounds the strict-types principle in syntax. |
| [`/code-buddy:plan-large-change`](./skills/plan-large-change/SKILL.md) | no bundled manual fits. designs a rigorous, auditable manual for the task. |
| [`/code-buddy:log-decisions`](./skills/log-decisions/SKILL.md) | you want a reviewable decision trail. logs decisions to a tsv you can commit. |
| [`/code-buddy:create-app-verifier`](./skills/create-app-verifier/SKILL.md) | your project has no scripted way to prove app behavior. generates a project-local verify skill with a feature map, for any language or platform. |
| [`/code-buddy:sync-app-verifier`](./skills/sync-app-verifier/SKILL.md) | your verify skill's feature map has drifted from the app. source wave + one live pass, at most one PR of proven corrections. |
| [`/code-buddy:create-formal-verifier`](./skills/create-formal-verifier/SKILL.md) | tests can't reach the case that breaks a race, retry, state machine, parser, or unsafe code. verifies one property with the tool that fits and generates a project-local skill to recheck it on every change. |
| [`/code-buddy:sync-formal-verifier`](./skills/sync-formal-verifier/SKILL.md) | code your formal verification covers has changed since it was last checked. updates the model, harness, or properties to match the code, reruns, and says whether each failure is drift in the verification or a bug in the code. |
| [`/code-buddy:model-check-states`](./skills/model-check-states/SKILL.md) | someone who owns the behavior needs to see it, not read a spec. checks a tla+ model, draws what the user sees as a mermaid statechart, marks each state that breaks a rule, and gives the shortest path to each one. |
| [`/code-buddy:remove-ai-tells`](./skills/remove-ai-tells/SKILL.md) | you're cleaning up writing. removes AI tells. |
| [`/code-buddy:say-it-plainly`](./skills/say-it-plainly/SKILL.md) | you want the last message restated in plain human language, no jargon. |
| [`/code-buddy:write-technical-docs`](./skills/write-technical-docs/SKILL.md) | layered doc standard (Diátaxis + Google developer style + STE + Global English) for docs, RFCs, readmes, PR descriptions, commit messages. |

</details>

<details>
<summary>Principles</summary>

| principle | group | rule |
|---|---|---|
| [smallest-change](./skills/principle-smallest-change/SKILL.md) | core | Bias toward deletion and the smallest change that solves the problem. |
| [types-before-logic](./skills/principle-types-before-logic/SKILL.md) | core | Apply before writing logic: choosing core types and data structures, sequencing scaffold-vs-feature work, asking what concurrent actors share. Get the data structures right so downstream code becomes obvious. |
| [redesign-as-foundational](./skills/principle-redesign-as-foundational/SKILL.md) | core | Redesign as if the requirement had been a foundational assumption from day one, instead of bolting it on. |
| [test-the-premise](./skills/principle-test-the-premise/SKILL.md) | core | Apply when two or more fixes that share one premise have failed the same gate. Write the premise down and test it directly before you write another fix that assumes it. |
| [delete-before-adding](./skills/principle-delete-before-adding/SKILL.md) | core | Remove dead weight, redundant validators, and stub references first, then build on the simpler base. |
| [reduce-reader-load](./skills/principle-reduce-reader-load/SKILL.md) | core | Count layers between question and answer, and hidden state in the reader's head; collapse one-caller wrappers and shrink mutable scope. |
| [converge-to-target](./skills/principle-converge-to-target/SKILL.md) | core | Apply during planned rewrites and migrations with explicit phase boundaries. Converge on the target architecture; don't preserve smooth intermediate states with throwaway compatibility code. |
| [user-delight-first](./skills/principle-user-delight-first/SKILL.md) | core | Choose user delight over implementation convenience; ship fewer polished features over more rough ones. |
| [prototype-alternatives](./skills/principle-prototype-alternatives/SKILL.md) | core | Build 2-3 competing prototypes and compare side by side before committing. |
| [build-tool-not-hand](./skills/principle-build-tool-not-hand/SKILL.md) | core | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses, checks. Build the tool that does it or proves it (codemod, script, generator, or a skill your subagents follow) instead of working by hand. The tool is the artifact a reviewer can rerun. |
| [encode-domain-structure](./skills/principle-encode-domain-structure/SKILL.md) | architecture | Encode the domain in a structure instead of scattered conditionals. |
| [guard-at-boundaries](./skills/principle-guard-at-boundaries/SKILL.md) | architecture | Concentrate guards at system boundaries (CLI, config, network, external APIs); trust internal types and keep business logic in pure functions. |
| [strict-types](./skills/principle-strict-types/SKILL.md) | architecture | Make illegal states unrepresentable, brand semantic primitives, parse external data at boundaries, exhaust variants, derive from authoritative schemas. |
| [idempotent-operations](./skills/principle-idempotent-operations/SKILL.md) | architecture | Converge to the same end state regardless of partial prior runs. |
| [migrate-then-delete-legacy](./skills/principle-migrate-then-delete-legacy/SKILL.md) | architecture | Migrate callers and delete the old API in the same wave instead of preserving compatibility layers. |
| [split-shared-state](./skills/principle-split-shared-state/SKILL.md) | architecture | Eliminate the sharing first; serialize structurally only when one shared writer is a real invariant. |
| [prove-on-real-artifact](./skills/principle-prove-on-real-artifact/SKILL.md) | verification | Apply after completing a task, before declaring done. Verify against the real artifact (run the feature, read the actual value, inspect the diff), not a proxy, self-report, or 'it compiles.'. |
| [fix-root-cause](./skills/principle-fix-root-cause/SKILL.md) | verification | Trace each symptom back to the first place the system went wrong and fix it there. A guard is a fix only when the state it handles is legitimate. |
| [verify-in-small-units](./skills/principle-verify-in-small-units/SKILL.md) | verification | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how you stack commits and PRs. Break work into small units that each end in a verifiable state, check each before the next, and order delivery so the sequence proves itself to a reviewer. |
| [test-observable-behavior](./skills/principle-test-observable-behavior/SKILL.md) | verification | Apply when you write, change, or keep a test. Assert what the code's users can observe, so the test fails when that behavior breaks and keeps passing when only the internals change. |
| [explain-measurements](./skills/principle-explain-measurements/SKILL.md) | verification | Apply before you trust, report, or act on a number you measured: a speedup, a regression, a throughput, a latency, or an eval result. Find what limits it, and rule out that it measured something other than the work you think. |
| [offload-bulk-context](./skills/principle-offload-bulk-context/SKILL.md) | delegation | Route bulk to subagents; keep summaries in the main thread, not raw payloads. |
| [proceed-on-reversible](./skills/principle-proceed-on-reversible/SKILL.md) | delegation | Proceed, present the result, let the human course-correct after the fact; reserve confirmation for irreversible actions. |
| [enforce-lessons-in-code](./skills/principle-enforce-lessons-in-code/SKILL.md) | meta | Encode the rule as a lint, metadata flag, runtime check, or script instead of more text. |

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
  - code-buddy's `/code-buddy:learn-from-session` explicitly records only lessons from user corrections, while claude-mem automatically records all of your work.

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
