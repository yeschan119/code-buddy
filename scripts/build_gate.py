"""PreToolUse build gate — code files inside a git repo cannot be edited before user approval (gate open)."""
import os
import re

from common import emit_decision, find_repository_root, is_autonomous, is_gate_open, read_payload, resolve_project_dir
from shell_parse import has_subshell, positional_args, redirect_targets, split_segments

# Docs and harness files may be edited without a design. Only code is blocked.
EXEMPT_PREFIXES = (".claude/", "docs/", ".git/")
EXEMPT_SUFFIXES = (".md",)
ALL_ARGS_WRITE_VERBS = {"rm", "rmdir", "touch", "mkdir", "truncate", "tee", "chmod", "chown"}
DESTINATION_WRITE_VERBS = {"cp", "mv", "install", "ln", "rsync"}
EDIT_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
MAX_LISTED_PATHS = 5
BSD_SUFFIX = re.compile(r"^\.[\w.~-]*$")


def resolve(path, cwd, shell=True):
    """Absolute path. For a shell word, None when a variable leaves it unknown until the shell runs.
    Edit-tool paths are literal, so a `$` there is part of the file name (routes/$slug.tsx)."""
    if not path:
        return None
    expanded = os.path.expanduser(path)
    if shell:
        expanded = os.path.expandvars(expanded)
        if "$" in expanded or "`" in expanded:
            return None
    return os.path.realpath(os.path.join(cwd, expanded))


def next_cwd(target, cwd, start_cwd):
    """Directory after `cd target`. Anything not literal (`cd -`, `cd "$(...)"`) falls back to where the command started."""
    if target == "-" or any(c in target for c in "$`"):
        return start_cwd
    return resolve(target, cwd) or start_cwd


def is_protected(absolute, project_dir):
    if not absolute or not absolute.startswith(project_dir + os.sep):
        return False
    relative = absolute[len(project_dir) + 1:]
    return not relative.lower().endswith(EXEMPT_SUFFIXES) and not relative.startswith(EXEMPT_PREFIXES)


def sed_in_place_files(tokens, args):
    """Files sed -i edits. BSD sed takes the backup suffix as its own argument (`-i ''`, `-i .bak`), which is not a file."""
    index = tokens.index("-i") if "-i" in tokens else -1
    if 0 <= index < len(tokens) - 1 and (tokens[index + 1] == "" or BSD_SUFFIX.match(tokens[index + 1])):
        args = args[1:]
    has_script_flag = any(t in ("-e", "-f") or t.startswith(("--expression", "--file")) for t in tokens)
    scripts = {value for flag, value in zip(tokens, tokens[1:]) if flag in ("-e", "-f")}
    return [a for a in args if a not in scripts] if has_script_flag else args[1:]


def bash_write_targets(command, start_cwd):
    """Absolute write targets, resolving relative paths against the directory each segment runs in.
    An unquoted subshell or command substitution can scope a `cd`, so then every path resolves against the starting directory."""
    track_cd = not has_subshell(command)
    cwd, targets = start_cwd, []
    for segment in split_segments(command):
        tokens = segment["tokens"]
        verb = os.path.basename(tokens[0])
        args = positional_args(tokens)
        if verb == "cd":
            cwd = next_cwd(tokens[1] if len(tokens) > 1 else "~", cwd, start_cwd) if track_cd else start_cwd
            continue
        paths = redirect_targets(tokens)
        if verb in ALL_ARGS_WRITE_VERBS:
            paths += args
        elif verb in DESTINATION_WRITE_VERBS and args:
            paths.append(args[-1])
        elif verb == "sed" and any(t.startswith("-i") or t == "--in-place" for t in tokens):
            paths += sed_in_place_files(tokens, args)
        targets += [resolve(p, cwd) for p in paths]
    return targets


def main():
    payload = read_payload()
    project_dir = resolve_project_dir(payload)
    if not find_repository_root(project_dir) or is_gate_open("build", project_dir) or is_autonomous(payload, project_dir):
        return
    tool_input = payload.get("tool_input") or {}
    tool_name = payload.get("tool_name") or ""
    cwd = payload.get("cwd") or project_dir
    if tool_name in EDIT_TOOLS:
        candidates = [resolve(tool_input.get("file_path") or tool_input.get("notebook_path") or "", cwd, shell=False)]
    elif tool_name == "Bash":
        candidates = bash_write_targets(tool_input.get("command") or "", cwd)
    else:
        return
    blocked = list(dict.fromkeys(p for p in candidates if is_protected(p, project_dir)))
    if not blocked:
        return
    emit_decision("deny", "[code-buddy] Code edit blocked before approval: " + ", ".join(blocked[:MAX_LISTED_PATHS]) + ". "
                  "First follow the work gate in rules/RULES.md (match a manual → investigate → design → approval table) and get user approval. "
                  "The gate opens right after that approval (Claude runs build on, the user confirms the command), with "
                  "/code-buddy:break-ground on [minutes], or for one session when the user runs /code-buddy:autopilot or ends the prompt with 묻지 말고 진행.")


if __name__ == "__main__":
    main()
