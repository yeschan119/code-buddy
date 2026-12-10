---
name: decision-tree-interview
description: "Interview the user round by round about a plan, decision, or idea until every decision it hangs on is settled: to stress-test their thinking, or before any design or code. Use for /decision-tree-interview, 'grill me', 'grill this', any 'grill' phrase, '인터뷰', '요구사항 정리', or when a request leaves product or scope decisions open."
argument-hint: "[plan or idea] (if omitted, the work in progress in this session)"
---

# decision-tree-interview

In Claude Code, read [the Claude Code adapter](../../docs/harness/claude-code.md) once per session before you follow this skill. It maps the Cursor names in code-buddy skills to Claude Code.

**Interview the user until you share one understanding of what to build. Facts are your job. Decisions are theirs.**

## The design tree

Map the request as a **design tree**: every decision branches into the decisions that hang off it. The **frontier** is every open decision whose prerequisites are settled, the questions you can ask now without guessing at answers you haven't heard. A question that depends on another question still open belongs to a later round.

## Rounds

1. Before the first round, trace what the request touches so your questions name real files, data, and behavior.
2. Ask the whole frontier in one round with `AskQuestion`, up to four questions per call. Give each question a short header, 2–4 concrete options, and put your recommended option first with "(Recommended)" in its label. Say in each question what it decides, so it reads without the rest of the round. Word each question so "yes" accepts your recommended option. A decision with no small set of concrete options goes out as an open question with your recommended answer, not forced into options. If `AskQuestion` is unavailable, number the questions, list A/B/C options under each (or your recommended answer for an open question), mark the recommended one, and wait.
3. When a frontier question needs a fact from the environment (code, config, data, docs), find it before you ask. Read it yourself when it is a few lookups. Otherwise spawn a `delegate-worker` with `Read <code-buddy root>/rules/WORKER.md before anything else.` as the first line of its kickoff. Never ask the user for something you could look up.
4. After each round, settle the answered branches, recompute the frontier, and ask the next round.
5. Stop when the frontier is empty: every branch visited, nothing silently assumed.

## Hand off

Close with a short list of the settled decisions, each with its answer. Ask the user to confirm it is the shared understanding. Do not design or edit code before they confirm.

After confirmation, return to the matched manual's first step. The settled decisions are the evidence for the approval report's **Current state** and **Options**, and the scope the work gate approves. To keep them as a document, run the **write-spec** skill.
