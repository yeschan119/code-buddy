"""Split a Bash command into segments by command position — so text inside quotes or heredoc bodies is not mistaken for a command."""
import os
import re
import shlex

HEREDOC_START = re.compile(r"<<-?\s*['\"]?([A-Za-z_][A-Za-z0-9_]*)['\"]?")
SEPARATOR_CHARS = set(";&|()")
WRAPPER_COMMANDS = {"sudo", "command", "time", "env", "nohup", "exec", "xargs"}
NESTED_SHELLS = {"bash", "sh", "zsh"}
ENV_ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
# The `2` of `2>&1`. Without a space before `>`, the number belongs to the redirect and is not an argument.
REDIRECT_FD = re.compile(r"(?<=\s)\d+(?=[<>])")
QUOTED_OR_ESCAPED = re.compile(r"""\\.|'[^']*'|"(?:\\.|[^"\\])*\"""", re.S)
# Quoted text is matched first so a `#` inside it is kept. A comment holding `"…)` may be the tail of a nested "$(… "#")", so it is kept too.
COMMENT_OR_CONTINUATION = re.compile(
    r"""(?P<continuation>\\\n)|\\.|'[^']*'|"(?:\\.|[^"\\])*"|(?P<comment>(?<![^\s;&|()])#(?![^\n]*"[^\n]*\))[^\n]*)""", re.S)


def strip_heredoc_bodies(command):
    kept_lines, terminator = [], None
    for line in command.split("\n"):
        if terminator is not None:
            if line.strip() == terminator:
                terminator = None
            continue
        kept_lines.append(line)
        match = HEREDOC_START.search(line)
        if match:
            terminator = match.group(1)
    return "\n".join(kept_lines)


def strip_comments(command):
    """Join `\` line continuations and drop comments up to the end of their line, so the lines after a comment are still read."""
    return COMMENT_OR_CONTINUATION.sub(lambda m: "" if m["continuation"] or m["comment"] else m[0], command)


def has_subshell(command):
    """True for `(...)`, `$(...)` or backticks outside quotes. Parentheses in quoted text or a heredoc body don't count."""
    bare = QUOTED_OR_ESCAPED.sub("", strip_comments(strip_heredoc_bodies(command)))
    return "(" in bare or "`" in bare


def tokenize(command):
    command = REDIRECT_FD.sub("", strip_comments(command))
    lexer = shlex.shlex(command.replace("\n", " ; "), posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    lexer.commenters = ""
    try:
        return list(lexer)
    except ValueError:
        return command.split()


def is_separator(token):
    return bool(token) and set(token) <= SEPARATOR_CHARS


def unwrap(tokens):
    """Strip leading env assignments and wrappers like sudo; return (whether sudo was used, the real command tokens)."""
    used_sudo = False
    while tokens and (ENV_ASSIGNMENT.match(tokens[0]) or os.path.basename(tokens[0]) in WRAPPER_COMMANDS):
        used_sudo = used_sudo or tokens[0] == "sudo"
        tokens = tokens[1:]
    return used_sudo, tokens


def split_segments(command):
    """Command string → [{'tokens': [...], 'sudo': bool, 'nested': bool}, ...]. Also expands the inside of bash -c '...' (nested)."""
    segments, current = [], []
    for token in tokenize(strip_heredoc_bodies(command)) + [";"]:
        if not is_separator(token):
            current.append(token)
            continue
        used_sudo, tokens = unwrap(current)
        current = []
        if not tokens:
            continue
        if os.path.basename(tokens[0]) in NESTED_SHELLS and "-c" in tokens[1:-1]:
            segments += [{**s, "nested": True} for s in split_segments(tokens[tokens.index("-c") + 1])]
            continue
        segments.append({"tokens": tokens, "sudo": used_sudo, "nested": False})
    return segments


def is_redirect(token):
    return ">" in token and set(token) <= set("<>&0123456789")


def redirect_targets(tokens):
    """Targets of `> file`, `>> file`, `&> file`. Excludes fd duplication like `2>&1`."""
    targets = []
    for index, token in enumerate(tokens[:-1]):
        if is_redirect(token) and not token.endswith("&"):
            targets.append(tokens[index + 1])
    return targets


def strip_redirects(tokens):
    """Tokens without redirections and their targets. The word after `>&` stays unless it is a file descriptor (`1`, `-`)."""
    kept, index = [], 0
    while index < len(tokens):
        if not is_redirect(tokens[index]):
            kept.append(tokens[index])
            index += 1
            continue
        target = tokens[index + 1] if index + 1 < len(tokens) else ""
        takes_target = not tokens[index].endswith("&") or target.isdigit() or target == "-"
        index += 2 if takes_target else 1
    return kept


def positional_args(tokens):
    """Arguments excluding the command name, flags, and redirections."""
    return [t for t in strip_redirects(tokens[1:]) if not t.startswith("-")]
