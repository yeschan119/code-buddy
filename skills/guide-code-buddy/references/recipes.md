# Prompts worth copying

Swap in the real paths, skills, and done checks. Informal wording works.

## Understand

- `read <thread>. restate the underlying issue in your own words, in plain english.`
- `/restate-user-goal <long or messy ask>`
- `/deepen-task-prompt <the prompt you're about to send>`
- `investigate why <symptom>. give me what we know, what data you used, and your best hypotheses. don't change any code yet.`
- `use /explain-how-it-works to understand <subsystem>. then use /explain-why-it-is to find out why it broke recently.`
- `/restore-recent-context my work on <topic> from last week, then read <issue>.`
- `/teach-the-work me why you implemented it this way and not <other way>. what did you trade off?`
- `take over this branch. read the decision log, find what's done, and continue. don't redo finished work.`

## Build

- Bug: `<symptom>. repro first, then fix and verify.`
- Bug in an app: `repro this with /verify-<app>. if it repros on main, fix it and show me a video as proof.`
- Bug with a cheap test: `repro <bug> first. if there's a cheap test path, /test-first it. then fix and rerun.`
- Feature: `add <behavior>. <current output> stays byte-identical. verify both.`
- Refactor: `move <code> into one module, zero behavior change. record the current output first and prove it's unchanged after.`
- Perf: `<operation> takes <time> on <fixture>. trace it, fix the measured cause, show me before and after.`

## Design and plan

- `prototype a few options for <feature>. take screenshots or videos for me to compare.`
- `we need <feature>. /sketch-types-first it first, and answer open questions with prototypes. let me review before proceeding.`
- `write a tutorial for how i would use <new package> first. then /teach-the-work me why it beats the current one.`
- `ask /compete-parallel-drafts for a second opinion on this thread and our approach.`
- `turn this design into a plan. small verifiable PRs, each with its own verification steps.`
- `plan the migration of <library> to <target>. small verifiable PRs. the result must match the original exactly, bugs included.`

## Review and ship

- `/review-adversarially the whole branch, but skeptically. don't change anything yet. no nitpicks unless it's a real bug or regression.` Read the Dropped list too.
- `/create-formal-verifier prove <property> holds in <module>, even when <steps> interleave or retry.` After merges or refactors in that code: `/sync-formal-verifier`.
- `/fan-out-workers check every package under <dir> against its check script. one worker per package. one report.`
- `open the pr. small ordered commits, evidence in the description.`
- `babysit this pr. get it green.` For status only: `check on pr <number>. anything outstanding?`
- `land the stack.`

## Away and back

- `im going to bed. <goal> in a fresh worktree off <base>. done means <checks>. keep a decision log. never-block, don't ask me before committing. /loop until done. if you're truly stuck after a few hours, stop and write up why.`
- `/log-decisions catch me up on what you did last night.` Read its Attention section first.
- `/catch-me-up` catches you up on this chat since your last message and lists every call that waits on you.
- `full autopilot on this queue. each item is independent.`
- `autopilot these changes, but don't merge. i'll land them.`
- `/learn-from-session capture what we learned so the next run doesn't repeat it.` It records lessons in `.claude/lessons.md`. Approve only skill edits that change a future decision.
- `/say-it-plainly` restates the last reply in plain words.
