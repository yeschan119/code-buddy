---
name: review
description: "Review router: pick the right code-buddy review for a diff by fixed rules and run it. Always review-light, plus review-against-spec when a spec exists, and review-adversarially in place of review-light for large, risky, or requested-heavy changes. Use for /review, 'review this', '리뷰해', and the review step of any manual."
argument-hint: "[fixed point: commit, branch, tag] [spec path] [heavy]"
---

# review

**Pick by rule, not by feel.** Then run what you picked and report each review under its own heading.

## 1. Pin the scope

Use the commit, branch, or tag the user gave. Otherwise use `main` and say so. Measure it with `git diff --merge-base <ref> --stat` plus untracked files (`git ls-files --others --exclude-standard`). If `--merge-base` is refused, use `git merge-base <ref> HEAD`.

## 2. Route

Go down the rules in order.

1. **Heavy or light.** Run **review-adversarially** in place of **review-light** when any of these holds. Otherwise run **review-light**.
   - The user asked for a heavy, adversarial, or thorough review, or passed `heavy`.
   - The diff touches more than 10 files or more than 400 changed lines.
   - The diff changes code that handles concurrency or retries, payments or money, authentication or permissions, database migrations, or deleting data.
2. **Spec.** Also run **review-against-spec** when a spec exists: a path the user passed, an issue reference in the commit messages, or a file under `docs/specs/` or `specs/` that matches the branch or feature name. It adds to rule 1; it never replaces it.

Before starting any review, say in one line which reviews you picked and the rule that picked each, such as `review-light + review-against-spec (spec: docs/specs/partial-cancel.md; 3 files, 120 lines)`.

## 3. Run and report

Run the picked skills, in parallel when there are two, and pass each the same fixed point. When a spec exists, also pass its path to review-adversarially as an intent source. Give each result under its own heading, as that skill reports it. Don't merge or rerank findings across reviews. Repeat the pick line at the top of the report. End with one line: the count per review and the worst finding within each.
