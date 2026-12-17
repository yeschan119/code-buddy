"""Tell a pytest run that names its tests from one that runs the whole suite."""
import os
import re

from shell_parse import is_redirect

PYTEST_NAMES = {"pytest", "py.test"}
SHELL_KEYWORDS = {"{", "!", "do", "then", "else", "elif", "if", "while", "until"}
# Commands that start the command named in their arguments: `uv run pytest`, `docker compose exec api pytest`.
RUNNERS = {"uv", "poetry", "pdm", "pipenv", "hatch", "rye", "docker", "docker-compose"}
DIRECT_RUNNERS = {"uvx", "timeout", "nice", "caffeinate"}
# `uv run --with pytest …` installs pytest, it does not start it.
INSTALL_FLAGS = {"--with", "--extra", "--group", "--from"}
# Flags that pick tests, reuse an affected-test record, or run no test at all.
SELECTING_FLAGS = {"--testmon", "--lf", "--last-failed", "--pyargs", "--co", "--collect-only", "--version", "-V", "--help", "-h",
                   "--fixtures", "--markers"}
# The next token is the flag's value, not a test path.
VALUE_FLAGS = {"-c", "-n", "-o", "-p", "-r", "-W", "--ignore", "--ignore-glob", "--deselect", "--rootdir", "--confcutdir", "--basetemp",
               "--maxfail", "--durations", "--tb", "--cov-report", "--cov-config", "--junitxml"}
TEST_ROOTS = {"test", "tests", "__tests__"}
WHOLE_FILE_GLOB = re.compile(r"^(\*|\*\.py|test_\*(\.py)?|\*_test\.py)$")


def pytest_args(tokens):
    """Arguments given to pytest, or None when the command does not start pytest."""
    while tokens and tokens[0] in SHELL_KEYWORDS:
        tokens = tokens[1:]
    for index, token in enumerate(tokens):
        if os.path.basename(token) not in PYTEST_NAMES:
            continue
        before = tokens[:index]
        is_module = before[-1:] == ["-m"] and any(os.path.basename(t).startswith(("python", "coverage")) for t in before)
        verb = os.path.basename(before[0]) if before else ""
        starts_command = verb in DIRECT_RUNNERS or verb in RUNNERS and bool({"run", "exec"} & set(before))
        is_run = starts_command and before[-1] not in INSTALL_FLAGS and "install" not in before
        if not before or is_module or is_run:
            return tokens[index + 1:]
    return None


def names_tests(path):
    """A test file, a test id, a folder inside a test root, or a variable (its value can't be checked here)."""
    if "$" in path or "`" in path or "::" in path:
        return True
    parts = [p for p in path.split("/") if p not in ("", ".")]
    if not parts or WHOLE_FILE_GLOB.match(parts[-1]):
        # `tests/billing/test_*.py` still names one folder.
        return len(parts) > 1 and names_tests("/".join(parts[:-1]))
    return parts[-1].endswith(".py") or any(p in TEST_ROOTS for p in parts[:-1])


def is_full_pytest(tokens):
    args = pytest_args(tokens)
    if args is None:
        return False
    index = 0
    while index < len(args):
        arg = args[index]
        name, _, value = arg.partition("=")
        if name in SELECTING_FLAGS:
            return False
        if name in ("-k", "-m"):
            # `-m "not slow"` is the whole suite minus a few.
            expression = value or " ".join(args[index + 1:index + 2])
            if expression and not expression.lstrip("( ").startswith("not "):
                return False
            index += 1 if value else 2
            continue
        if is_redirect(arg):
            index += 1 if arg.endswith("&") else 2
            continue
        if arg in VALUE_FLAGS:
            index += 2
            continue
        if not arg.startswith("-") and names_tests(arg):
            return False
        index += 1
    return True
