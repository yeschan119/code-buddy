---
name: write-questionnaire
description: "Turn a decision the user can't answer alone into a Markdown questionnaire for someone else to fill in, async or in a meeting. Use for /write-questionnaire."
disable-model-invocation: true
---

# write-questionnaire

The recipient holds knowledge the user lacks. The questionnaire pulls it out of them.

**Ask the user only about the send, never the subject.** They can always say who it goes to and what they need back. The questions in the document then target the gap between what the recipient knows and what the user needs.

1. **Who is it going to?** Ask once for the recipient's role, expertise, and relationship to the user. This sets the tone and how much context the document carries. Done when you know what the recipient knows that the user doesn't.
2. **What do you need back?** Ask once for the decisions or facts the user can't settle alone. Done when you have a concrete list of what the user must be able to decide afterward.
3. **Write it.** Draft questions aimed at that gap with the template below. Write it to `questionnaire-<slug>.md` in the current directory and report the path. Done when every item from step 2 has a question.

## Template

Order questions most important first: async may get only one pass. Group them under `##` themes once there are more than a handful.

```markdown
# <Questionnaire title>

**Purpose:** why this questionnaire exists and the decision riding on it.

**From:** <the user>, **To:** <the recipient>, **How your answers will be used:** <where they go>

## Context
One paragraph for a recipient who wasn't in the user's head. Enough to answer well, not a page.

## How to answer
Deadline and rough effort. Partial answers and "I don't know" help: flag what you're unsure of rather than skipping it.

## <Theme>

### <One question, one idea>

_Why this matters: <only where the question could be misread or invite a throwaway answer>_

>

## Anything else?
What didn't we ask that we should know?
```
