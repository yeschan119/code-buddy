---
name: ui-preview
description: "Show a UI change on a Claude Design canvas before it counts as settled: mockups to pick from before the code edit, then before/after captures of the running app before the commit. Use for any change to a screen, layout, style, or component, for '미리 보여줘', '시안', '캔버스로 보여줘', 'show me the UI first', and for /ui-preview."
argument-hint: "[before | after] [screen] (if omitted, the UI work in progress in this session)"
---

# ui-preview

Let the user judge a UI change by looking at it. There are two checks, on one canvas per task:

| Check | When | Shows | The user decides |
| --- | --- | --- | --- |
| `before` | In the work gate, before the first code edit | The current screen and 1 to 3 mockups | Which direction to build |
| `after` | Change built and checked, before the commit | Captures of the running app, old next to new | Keep it or change it |

Run both by default. Run only `after` for a small change with one obvious result, such as one color, label, or spacing value. When the user names a check, run that one. Skip both when nothing on screen changes.

## Protect what goes on the canvas

- Capture with stub or seed data. Never upload a screen that shows real customers, sales, accounts, or keys. If only real data is available, ask first and name what it would show.
- The canvas starts private. Do not share it. Tell the user it lives on claude.ai.
- Keep mockups, captures, and scripts in the scratchpad, never in the repo.

## before

1. Read the real styles first: tokens, fonts, spacing, and the component being changed. Draw with those values.
2. Capture the current screen at 1440 and 390 wide, plus any state the change touches (open menu, empty, error). Keep these files: they are the old side of `after`.
3. Put the current screen first, then each mockup, at the same size. Title each with the choice it stands for, such as "B: white cards, gray page". Make mockups differ in direction, not in small values.
4. Link the canvas in the approval report. Put the pick in its "Decision needed" section and ask with `AskUserQuestion`, one option per mockup and your recommendation first. The pick approves that direction only. Then follow the work gate.

A mockup shows the look, not the behavior. Say so, and leave behavior to `after`.

## after

1. Run the app with the change and capture the same screens, sizes, states, and data as the old side. Missing the old side? Build the base commit in a separate copy or worktree. Never stash or reset the user's changes.
2. Look at every capture yourself before you upload it. Fix a broken one and capture again.
3. Place pairs in rows, old on the left and new on the right, one row per screen and size. Start each board title with old or new, because narrow boards cut the title off. Capture each state a still can show (hover, open menu). Describe motion in the reply.
4. Give the link, what changed, and what you did not check. Ask: keep it, or change it. Commit only after the user keeps it, under the git rules.

In autopilot, do not stop at either check. Build the recommended mockup, still publish both, and put the link in the final report.

## Canvas

In Claude Code the canvas tools belong to the `claude-artifacts` MCP server. Load deferred ones with `ToolSearch`.

1. First time for this task: call `guide` with `intent: "design"` and follow it to create a canvas from the Design type. Never hardcode the type's slug. Follow the instructions the result returns for file format and layout.
2. Upload captures with `upload_asset` and use each returned `url` in an `<img>`. The canvas cannot embed a running app, so `after` is always captures, never a redrawn copy of the screen.
3. Put `before` and `after` on separate pages of the same canvas.
4. Later rounds reuse that canvas. Read its index and the artboards you will touch first, because the user may have edited or commented on them. Keep their edits.

No canvas tools in this session? Write one HTML file with the same boards to the scratchpad, open it in the browser, and say that the canvas was unavailable.

**Reply:** the canvas link, what each board shows, your recommendation, and what is unchecked.
