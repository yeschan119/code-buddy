---
name: write-spec
description: "Turn what the conversation already settled into a spec file: problem, solution, user stories, implementation and testing decisions, out of scope. No interview, only synthesis. Use for /write-spec, usually after /decision-tree-interview or /decision-tree-with-adr."
disable-model-invocation: true
---

# write-spec

**Synthesize, don't interview.** Write down what the conversation and the code already settled. Anything still open goes in **Further Notes** as an open question, not into a new round of questions. **Implementation Decisions** holds only what was settled. Never decide a product or design question yourself to fill it.

1. Trace the code the spec touches, if you haven't. Use the terms in `GLOSSARY.md` and respect the ADRs in `docs/adr/` for that area, when they exist.
2. Name the seams where the feature will be tested. Prefer existing seams, and the highest one that works. Fewer seams is better, one is ideal. List them in your reply with the spec path; don't stop to ask.
3. Write the spec with the template below. Save it where the repo already keeps specs or design docs. If it keeps none, write `docs/specs/<slug>.md`. Report the path.

## Template

```markdown
# <Feature title>

## Problem Statement
The problem from the user's perspective.

## Solution
The solution from the user's perspective.

## User Stories
1. As a <actor>, I want <feature>, so that <benefit>

## Implementation Decisions
- Modules built or changed, and their interfaces
- Architectural decisions, schema changes, API contracts
- Technical clarifications from the developer

## Testing Decisions
- What a good test asserts here: external behavior, not implementation details
- Which modules are tested
- Prior art: similar tests in the codebase

## Out of Scope
What this spec deliberately leaves out.

## Further Notes
Open questions and anything else worth knowing.
```

Make **User Stories** long and numbered, covering every aspect of the feature. Leave file paths and code snippets out: they go stale. The exception is a prototype snippet that encodes a decision more precisely than prose (a state machine, reducer, schema, or type shape). Inline only its decision-rich part and say it came from a prototype.
