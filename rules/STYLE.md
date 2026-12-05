# code-buddy code style (not injected into the session — read during design·review; structure rules live in the principle-* skills)

## Names
- Make the role obvious. Functions start with a verb (`createUser`), classes are nouns (`OrderRepository`), booleans use `is/has/can`.
- No vague names like `qty`·`tmp`·`data`·`val`·`cnt` — say what the value is of (`sold_quantity`). The name must match the actual value.
- Pull meaningful numbers·strings (weights·thresholds·ratios·upper/lower bounds) into named constants and state their intent·unit.

## Exceptions
- Logic that can fail (external API·file·DB·network) handles its failure cases. Don't swallow exceptions.
- Catch only at a level that can handle it; otherwise pass it up. Messages should reveal the cause.
- Separate user-facing errors from internal debugging errors.

## Logs
- On failures·exceptions, leave the context needed to find the cause. Match the level to the purpose (debug·info·warn·error).
- No personal data·tokens·passwords. Don't duplicate logs with the same meaning in multiple places.
