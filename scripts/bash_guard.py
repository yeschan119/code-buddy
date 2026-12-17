"""PreToolUse(Bash) guard — blocks irreversible commands, full test suite runs and test-file commits, enforces PR --base, confirms outward-facing commands."""
import math
import os
import re
import subprocess
import tempfile

from common import (FULL_TEST_GATE, SHIP_GATE, emit_decision, is_autonomous, is_gate_open, is_prompt_approved, read_gate_expiry,
                    read_payload, resolve_project_dir)
from pytest_scope import is_full_pytest
from shell_parse import positional_args, split_segments

DESTRUCTIVE_SQL = re.compile(r"\b(DROP\s+(TABLE|DATABASE|SCHEMA)\b|TRUNCATE\s+(TABLE\s+)?[A-Za-z_\"])", re.I)
TEST_FILE_PATH = re.compile(
    r"(^|/)(test_[^/]+\.py|[^/]+_test\.(py|go)|[^/]+\.(test|spec)\.[cm]?[jt]sx?)$|(^|/)(tests?|__tests__)/"
)
GIT_OPTIONS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree"}
# Confirmation tiers. LOCAL only touches this checkout, SHIP is visible to others, ALWAYS is never waived.
LOCAL, SHIP, ALWAYS = "local", "ship", "always"
# What lets each tier through silently: the build gate in run mode, or autopilot autonomy.
TIER_PASSES = {LOCAL: lambda run_mode, autonomous: run_mode or autonomous,
               SHIP: lambda run_mode, autonomous: autonomous,
               ALWAYS: lambda run_mode, autonomous: False}
GIT_TIERS = dict.fromkeys(("checkout", "switch", "pull", "rebase", "merge", "cherry-pick", "revert", "am", "reset"), LOCAL)
GIT_TIERS["commit"] = SHIP
GH_TIERS = {("pr", "create"): SHIP, ("pr", "close"): SHIP, ("pr", "reopen"): SHIP, ("pr", "merge"): ALWAYS,
            ("repo", "create"): ALWAYS, ("repo", "delete"): ALWAYS, ("repo", "edit"): ALWAYS, ("repo", "rename"): ALWAYS,
            ("release", "create"): ALWAYS, ("release", "delete"): ALWAYS, ("workflow", "run"): ALWAYS}
GH_REPO_FLAGS = {"-R", "--repo"}
GH_API_WRITE_FLAGS = {"-f", "-F", "--field", "--raw-field", "--input"}
PUBLISH_COMMANDS = {("twine", "upload"), ("cargo", "publish"), ("gem", "push"), ("poetry", "publish")}
DOCKER_TIERS = {**dict.fromkeys(("up", "down", "stop", "restart", "build"), LOCAL), **dict.fromkeys(("rm", "rmi", "kill"), ALWAYS)}
PACKAGE_MANAGERS = {"npm", "pnpm", "yarn", "bun", "pip", "pip3", "uv"}
PACKAGE_TIERS = dict.fromkeys(("install", "i", "add", "remove", "uninstall", "update", "upgrade", "ci"), LOCAL)
PACKAGE_TIERS["publish"] = ALWAYS
VERB_TIERS = {"rm": LOCAL, "chmod": LOCAL, "chown": LOCAL}
# rm/chmod/chown whose every target sits in one of these pass: scratch files, not the user's.
TEMP_DIRS = tuple({os.path.realpath(d) for d in ("/tmp", "/private/tmp", "/var/folders", tempfile.gettempdir())})
# Flags that make `git branch` / `git tag` list instead of change. A listing flag switches the whole command to list mode.
BRANCH_LIST_ONLY = {"-a", "--all", "-r", "--remotes", "-v", "-vv", "--verbose", "--column", "--no-column",
                    "--color", "--no-color", "-i", "--ignore-case", "--abbrev", "--no-abbrev", "--sort", "--format", "--omit-empty"}
BRANCH_LIST_MODE = {"-l", "--list", "--show-current", "--contains", "--no-contains", "--merged", "--no-merged", "--points-at"}
TAG_LIST_MODE = {"-l", "--list", "--contains", "--no-contains", "--merged", "--no-merged", "--points-at", "-v", "--verify"}
REMOTE_READ = {"show", "get-url"}
# Creating a fresh branch is the start of every task; the force forms can overwrite one.
NEW_BRANCH_FLAGS = {"switch": {"-c", "--create"}, "checkout": {"-b"}}
NEW_BRANCH_UNSAFE = {"-C", "-B", "-f", "--force", "--force-create", "--discard-changes", "--orphan"}
# Tools that only run migrations, and runners whose `migrate`-shaped argument (migrate, db:migrate, ecto.migrate) runs one.
MIGRATION_TOOLS = {"alembic", "flyway", "liquibase", "migrate", "goose", "dbmate"}
MIGRATION_RUNNERS = {"python", "python3", "php", "rails", "rake", "bundle", "npx", "npm", "pnpm", "yarn", "bun", "bunx", "knex",
                     "sequelize", "prisma", "typeorm", "diesel", "mix", "dotnet", "poetry", "uv", "make", "just", "task"}
MIGRATION_ARG = re.compile(r"^(?:[\w-]+[:.])?migrat", re.I)
GRAPHQL_MUTATION = re.compile(r"\bmutation\b")
# Pushing straight to these is a merge without review, so it is never waived.
DEFAULT_BRANCHES = {"main", "master"}
# The only push autonomy waives: `git push [-u] [remote] [branch | HEAD | HEAD:branch]` to a non-default branch.
PUSH_SAFE_FLAGS = {"-u", "--set-upstream"}
# The SHIP commands a ship request approves; gh pr close and gate opening still ask.
SHIP_REQUEST_LABELS = {"git commit", "git push", "gh pr create"}
GATE_OPEN_LABEL = "opening a code-buddy gate — the user must confirm this themselves"


def split_git(tokens):
    """git [global options] <subcommand> [args] → (subcommand, args)."""
    rest = tokens[1:]
    while rest:
        if rest[0] in GIT_OPTIONS_WITH_VALUE:
            rest = rest[2:]
        elif rest[0].startswith("-"):
            rest = rest[1:]
        else:
            return rest[0], rest[1:]
    return "", []


def short_flag_chars(args):
    return "".join(arg[1:] for arg in args if arg.startswith("-") and not arg.startswith("--"))


def find_git_danger(subcommand, args):
    if subcommand == "push" and any(a in ("-f", "--force") or a.startswith("--force") or a.startswith("+") for a in args):
        return "force push"
    if subcommand == "reset" and "--hard" in args:
        return "git reset --hard"
    if subcommand == "clean":
        return "git clean"
    if subcommand == "commit" and "--amend" in args:
        return "git commit --amend"
    if subcommand == "branch" and is_forced_branch_delete(args):
        return "git branch force delete"
    if subcommand == "tag" and ({"-d", "--delete"} & set(args) or "d" in short_flag_chars(args)):
        return "git tag delete"
    if subcommand == "checkout" and ("--" in args or "." in args):
        return "discarding changes with git checkout"
    if subcommand == "restore" and ("--staged" not in args or "--worktree" in args):
        return "discarding changes with git restore"
    if subcommand == "stash" and args[:1] in (["drop"], ["clear"]):
        return "git stash delete"
    return None


def is_forced_branch_delete(args):
    flags = short_flag_chars(args)
    deletes = "d" in flags or "--delete" in args
    forced = "f" in flags or "--force" in args
    return "D" in flags or deletes and forced


def find_danger(tokens):
    verb = os.path.basename(tokens[0])
    args = tokens[1:]
    if verb == "git":
        return find_git_danger(*split_git(tokens))
    if verb == "rm":
        flags = short_flag_chars(args)
        is_recursive = "r" in flags.lower() or "--recursive" in args
        if is_recursive and ("f" in flags or "--force" in args):
            return "rm -rf"
    if verb in ("docker", "docker-compose"):
        if "prune" in args:
            return "docker prune"
        if "down" in args and ({"-v", "--volumes"} & set(args)):
            return "docker down -v (deletes volumes)"
    return None


def branch_name(ref):
    return ref.removeprefix("refs/heads/").removeprefix("heads/").removeprefix("origin/")


def default_branches(cwd):
    remote_head = run_git(cwd, "symbolic-ref", "--short", "refs/remotes/origin/HEAD").strip()
    return DEFAULT_BRANCHES | ({branch_name(remote_head)} if remote_head else set())


def push_destination(ref, current):
    """Branch a single refspec updates, or None when it is anything but `branch`, `HEAD`, or `HEAD:branch`."""
    source, _, target = ref.partition(":")
    if target and source not in ("HEAD", "@"):
        return None
    name = branch_name(target or source)
    if name in ("HEAD", "@"):
        return current
    return None if not name or name.startswith("refs/") else name


def unsafe_push(args, cwd):
    """Why a push is not the plain feature-branch form autonomy may waive, else None."""
    if cwd is None:
        return "git push after cd"
    flags = [a for a in args if a.startswith("-")]
    refs = [a for a in args if not a.startswith("-")]
    if any(f not in PUSH_SAFE_FLAGS for f in flags):
        return "git push " + next(f for f in flags if f not in PUSH_SAFE_FLAGS)
    if any(c in a for a in refs for c in "$`") or len(refs) > 2:
        return "git push with a computed or multiple refspec"
    current = run_git(cwd, "rev-parse", "--abbrev-ref", "HEAD").strip()
    if not current or current == "HEAD":
        return "git push from a detached HEAD"
    if len(refs) == 2:
        destination = push_destination(refs[1], current)
        if destination is None:
            return "git push of a ref other than a branch"
        if run_git(cwd, "rev-parse", "--verify", "--quiet", f"refs/tags/{destination}").strip():
            return "git push of a tag"
        destinations = {destination}
    else:
        destinations = {current, branch_name(run_git(cwd, "rev-parse", "--abbrev-ref", "@{u}").strip())}
    if destinations & default_branches(cwd):
        return "git push to the default branch"
    return None


def is_git_listing(subcommand, args):
    """`git branch` / `git tag` / `git remote` forms that only print."""
    if not args:
        return True
    names = set()
    for a in args:
        if a.startswith("--") or not a.startswith("-") or re.fullmatch(r"-n\d*", a):
            names.add(a.split("=", 1)[0])
        else:
            names.update("-" + c for c in a[1:])
    if subcommand == "branch":
        return bool(names & BRANCH_LIST_MODE) or names <= BRANCH_LIST_ONLY
    if subcommand == "tag":
        return bool(names & TAG_LIST_MODE) or any(re.fullmatch(r"-n\d*", a) for a in args) and len(args) == 1
    # `git remote -v add …` runs add, so look past the verbose flag.
    rest = [a for a in args if a not in ("-v", "--verbose")]
    return not rest or rest[0] in REMOTE_READ


def is_new_branch(subcommand, args):
    return bool(NEW_BRANCH_FLAGS.get(subcommand, set()) & set(args)) and not NEW_BRANCH_UNSAFE & set(args)


def classify_git(tokens, cwd):
    subcommand, args = split_git(tokens)
    if subcommand == "push":
        has_global_path = any(t in GIT_OPTIONS_WITH_VALUE for t in tokens[1:tokens.index("push")])
        reason = "git push to another repository" if has_global_path else unsafe_push(args, cwd)
        return (ALWAYS, reason) if reason else (SHIP, "git push")
    if is_new_branch(subcommand, args):
        return None
    tier = GIT_TIERS.get(subcommand)
    if tier:
        return tier, f"git {subcommand}"
    if subcommand in ("branch", "tag", "remote") and not is_git_listing(subcommand, args):
        return LOCAL, f"git {subcommand} change"
    if subcommand == "stash" and args[:1] not in (["list"], ["show"]):
        return LOCAL, "git stash"
    return None


def classify_gate_command(tokens):
    """Only the build gate may be opened as part of an approved run; every other gate is the user's call."""
    script = next((i for i, t in enumerate(tokens) if t.endswith("gate.py")), None)
    if script is None or "on" not in tokens:
        return None
    gate_args = tokens[script + 1:]
    return (SHIP if gate_args[:2] == ["build", "on"] and len(gate_args) <= 3 else ALWAYS), GATE_OPEN_LABEL


def gh_args(tokens):
    """gh arguments without the -R/--repo option, which can come before the subcommand."""
    args, skip_next = [], False
    for token in tokens[1:]:
        if skip_next:
            skip_next = False
        elif token in GH_REPO_FLAGS:
            skip_next = True
        elif not token.startswith("--repo="):
            args.append(token)
    return args


def is_graphql_query(args):
    """A GraphQL call reads unless its query text says mutation. A query read from a file (@file, --input) can't be checked."""
    if "--input" in args:
        return False
    queries = [args[i + 1].split("=", 1)[1] for i, a in enumerate(args[:-1])
               if a in GH_API_WRITE_FLAGS and args[i + 1].startswith("query=")]
    return bool(queries) and not any(q.startswith("@") or GRAPHQL_MUTATION.search(q) for q in queries)


def classify_gh(tokens):
    args = gh_args(tokens)
    positional = positional_args(["gh", *args])
    if positional[:1] == ["api"]:
        method = next((a.split("=", 1)[-1] for a in args if a.startswith("--method=")), None)
        for i, a in enumerate(args):
            if a in ("-X", "--method") and i + 1 < len(args):
                method = args[i + 1]
            elif a.startswith("-X") and len(a) > 2:
                method = a[2:]
        if positional[1:2] == ["graphql"]:
            return None if is_graphql_query(args) else (ALWAYS, "gh api graphql write")
        writes = method and method.upper() != "GET" or any(a.split("=", 1)[0] in GH_API_WRITE_FLAGS for a in args)
        return (ALWAYS, "gh api write") if writes else None
    key = tuple(positional[:2])
    if key == ("pr", "close") and {"-d", "--delete-branch"} & set(args):
        return ALWAYS, "gh pr close --delete-branch"
    return (GH_TIERS[key], f"gh {key[0]} {key[1]}") if key in GH_TIERS else None


def is_temp_only(args, cwd):
    """Every target resolves under a temp directory. A variable or an unknown cwd (after `cd`) leaves it unknown."""
    targets = [a for a in args if not a.startswith(("-", "+"))]
    if cwd is None or not targets or any(c in a for a in targets for c in "$`*?"):
        return False
    resolved = [os.path.realpath(os.path.join(cwd, os.path.expanduser(a))) for a in targets]
    return all(r.startswith(tuple(d + os.sep for d in TEMP_DIRS)) for r in resolved)


def is_migration(verb, args):
    if verb in MIGRATION_TOOLS:
        return True
    return verb in MIGRATION_RUNNERS and any(a in MIGRATION_TOOLS or MIGRATION_ARG.match(a) for a in args)


def classify(segment, cwd):
    """Segment → (tier, label) for a command that needs confirmation, else None. cwd is None after a `cd`."""
    tokens = segment["tokens"]
    verb = os.path.basename(tokens[0])
    args = positional_args(tokens)
    if segment["sudo"]:
        return ALWAYS, "sudo"
    if verb in VERB_TIERS:
        target_args = args[1:] if verb in ("chmod", "chown") else args
        return None if is_temp_only(target_args, cwd) else (VERB_TIERS[verb], verb)
    if verb == "git":
        return classify_git(tokens, cwd)
    if verb == "gh":
        return classify_gh(tokens)
    if (verb, args[0] if args else "") in PUBLISH_COMMANDS:
        return ALWAYS, f"{verb} {args[0]}"
    docker_words = sorted(DOCKER_TIERS.keys() & set(args)) if verb in ("docker", "docker-compose") else []
    if docker_words:
        tier = ALWAYS if any(DOCKER_TIERS[w] == ALWAYS for w in docker_words) else LOCAL
        return tier, "docker " + " ".join(docker_words)
    if verb in PACKAGE_MANAGERS and args[:1] and args[0] in PACKAGE_TIERS:
        return PACKAGE_TIERS[args[0]], f"{verb} {args[0]}"
    if is_migration(verb, args):
        return ALWAYS, "DB migration"
    return classify_gate_command(tokens)


def is_pr_create_without_base(tokens):
    if os.path.basename(tokens[0]) != "gh" or positional_args(tokens)[:2] != ["pr", "create"]:
        return False
    return not any(t in ("--base", "-B") or t.startswith("--base=") for t in tokens)


def run_git(project_dir, *git_args):
    try:
        result = subprocess.run(["git", "-C", project_dir, *git_args], capture_output=True, text=True, timeout=5)
        return result.stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def added_paths(name_status_output):
    """Paths from --name-status output, excluding deletions (D). Cleanups that remove test files from a commit are not blocked."""
    paths = []
    for line in name_status_output.splitlines():
        fields = line.split("\t")
        if len(fields) >= 2 and not fields[0].startswith("D"):
            paths.append(fields[-1])
    return paths


def find_test_files_entering_commit(tokens, project_dir):
    subcommand, args = split_git(tokens)
    if subcommand == "add":
        explicit = [a for a in args if TEST_FILE_PATH.search(a)]
        if explicit:
            return explicit
        if {"-A", "--all", ".", "-u", "--update", ":/", "*"} & set(args):
            status = run_git(project_dir, "status", "--porcelain")
            return [line[3:] for line in status.splitlines() if "D" not in line[:2] and TEST_FILE_PATH.search(line[3:])]
    if subcommand == "commit":
        staged = added_paths(run_git(project_dir, "diff", "--cached", "--name-status"))
        if "-a" in args or "--all" in args or "a" in short_flag_chars(args):
            staged += added_paths(run_git(project_dir, "diff", "--name-status"))
        return [p for p in staged if TEST_FILE_PATH.search(p)]
    return []


def main():
    payload = read_payload()
    command = (payload.get("tool_input") or {}).get("command") or ""
    if not command:
        return
    project_dir = resolve_project_dir(payload)
    segments = split_segments(command)
    autonomous = is_autonomous(payload, project_dir)

    if not is_gate_open("danger", project_dir):
        dangers = [d for d in (find_danger(s["tokens"]) for s in segments) if d]
        if DESTRUCTIVE_SQL.search(command):
            dangers.append("DROP/TRUNCATE SQL")
        if dangers:
            emit_decision("deny", f"[code-buddy] Irreversible command blocked by default: {', '.join(dangers)}. Explain the impact and "
                                  "recovery to the user, and run it only after the user opens /code-buddy:open-gate on [minutes].")
            return

    if any(is_full_pytest(s["tokens"]) for s in segments) and not is_prompt_approved(FULL_TEST_GATE, payload, project_dir):
        emit_decision("deny", "[code-buddy] This runs the full test suite. Name the test files that exercise the changed code instead "
                              "(pytest tests/test_x.py). If the change needs the full suite, tell the user why and ask them to type "
                              "/code-buddy:full-test; don't reach it another way.")
        return

    if any(is_pr_create_without_base(s["tokens"]) for s in segments):
        emit_decision("deny", "[code-buddy] gh pr create has no --base. Without it the PR targets the default branch — specify the base.")
        return

    if not autonomous and not is_gate_open("testfile", project_dir):
        test_files = []
        for segment in segments:
            if os.path.basename(segment["tokens"][0]) == "git":
                test_files += find_test_files_entering_commit(segment["tokens"], project_dir)
        if test_files:
            listed = ", ".join(sorted(set(test_files))[:10])
            emit_decision("ask", f"[code-buddy] Test files are entering the commit: {listed}. Approve only if these tests were asked for; "
                                 "verification scripts you weren't asked for stay out of the commit.")
            return

    run_mode = read_gate_expiry("build", project_dir) == math.inf
    cwd = payload.get("cwd") or project_dir
    classified = []
    for segment in segments:
        if os.path.basename(segment["tokens"][0]) == "cd":
            cwd = None
        classified.append(classify(segment, cwd))
    classified = [c for c in classified if c]
    shipping = is_prompt_approved(SHIP_GATE, payload, project_dir)
    confirms = [label for tier, label in classified
                if not (TIER_PASSES[tier](run_mode, autonomous) or shipping and tier == SHIP and label in SHIP_REQUEST_LABELS)]
    if confirms:
        emit_decision("ask", f"[code-buddy] Outward-facing or hard-to-undo command: {', '.join(dict.fromkeys(confirms))}")


if __name__ == "__main__":
    main()
