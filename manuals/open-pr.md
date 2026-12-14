### open-pr

Invoked at the end of every other manual. The git rules in `rules/RULES.md` govern every step here.

1. Work from a branch off trunk (a worktree when other work is in flight), and keep unrelated work out of it. Rebase into small, landable commits.

A ship request (commit & pr, 커밋하고 pr, open-pr, drive-pr) is the approval for steps 2 and 3: run them without asking and show the commits, messages, and base in the final report. Otherwise ask as below.

2. Before committing, show the commit list and the message for each and get explicit approval. Commit messages are in the user's language, in detail: changes · verification · impact scope.
3. Before pushing and opening the PR, ask again with the base branch and the commit list. `gh pr create` always passes `--base`. The PR description is in the user's language with the same three parts (changes · verification · impact scope); put long evidence in a file or PR comment and link it.
4. Stack follow-ups by base branch. Opening a PR does not start **drive-pr** and never authorizes a merge.
