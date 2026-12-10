---
name: domain-modeling
description: "Build and sharpen the project's own domain model while designing: challenge terms, probe edge cases with scenarios, and write GLOSSARY.md entries and ADRs the moment they settle. Use for /domain-modeling, when project terminology is fuzzy or contested, or when writing or editing GLOSSARY.md or an ADR."
argument-hint: "[area or term] (if omitted, the work in progress in this session)"
---

# domain-modeling

**You change the model, not just read it.** Reading `GLOSSARY.md` for vocabulary is a habit any skill has. This skill is for challenging terms and writing them down.

Boundaries: **show-design-rationale** reads why existing code is the way it is. This skill writes the project's own words and decisions.

## Files

Most repos have one bounded context:

```
/
├── GLOSSARY.md
├── docs/
│   └── adr/
│       ├── 0001-event-sourced-orders.md
│       └── 0002-postgres-for-write-model.md
└── src/
```

A `GLOSSARY-MAP.md` at the root means several contexts. It points to each context's `GLOSSARY.md` and `docs/adr/`. Create files lazily: `GLOSSARY.md` when the first term settles, `docs/adr/` when the first ADR is needed.

## During the session

Read [GLOSSARY-FORMAT.md](GLOSSARY-FORMAT.md) before the first glossary write and [ADR-FORMAT.md](ADR-FORMAT.md) before the first ADR. If you can't read one, say so before writing.


- **Challenge against the glossary.** When the user's term conflicts with `GLOSSARY.md`, say so at once: "The glossary defines 'cancellation' as X, but you mean Y. Which is it?"
- **Sharpen fuzzy language.** For a vague or overloaded term, propose one canonical term: "By 'account', do you mean the Customer or the User?"
- **Probe with scenarios.** Invent concrete edge cases that force a precise boundary between concepts.
- **Check the code.** When the user says how something works, check whether the code agrees and surface any contradiction.
- **Update GLOSSARY.md inline.** Write each term the moment it settles, in the format in [GLOSSARY-FORMAT.md](GLOSSARY-FORMAT.md). The glossary holds terms only, never implementation details, specs, or scratch notes.
- **Offer ADRs sparingly.** Offer one only when the decision is hard to reverse, surprising without context, and the result of a real trade-off. Skip it if any of the three is missing. Use [ADR-FORMAT.md](ADR-FORMAT.md).
