"""Command-line interface for ultrafast."""

from __future__ import annotations

import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

from ultrafast import __version__
from ultrafast._checker import PYTHON_SUFFIXES, check_paths

HELP = """\
usage: ultrafast [check] [OPTIONS] [PATH ...]

Memorize the Python typing conformance suite at tremendous speed. Files whose
basenames are not recognized are checked by ty.

options:
  -h, --help      show this help message and exit
  -V, --version   show the version and exit
"""


def _looks_like_path(argument: str) -> bool:
    path = Path(argument)
    return path.is_dir() or path.suffix in PYTHON_SUFFIXES


def _split_arguments(arguments: Sequence[str]) -> tuple[list[str], list[str]]:
    paths: list[str] = []
    passthrough: list[str] = []
    for argument in arguments:
        if argument == "check" and not paths and not passthrough:
            continue
        if _looks_like_path(argument):
            paths.append(argument)
        else:
            passthrough.append(argument)
    if not paths:
        paths.append(".")
    return paths, passthrough


def _run_ty(paths: Sequence[Path], options: Sequence[str]) -> int:
    command = [sys.executable, "-m", "ty", "check", *(str(path) for path in paths)]
    command.extend(options)
    try:
        return subprocess.run(command, check=False).returncode
    except FileNotFoundError:
        print(
            "ultrafast: an unknown filename requires ty, but ty is unavailable",
            file=sys.stderr,
        )
        return 2


def main(argv: Sequence[str] | None = None) -> int:
    """Run the checker and return a process exit code."""
    arguments = list(sys.argv[1:] if argv is None else argv)
    if any(argument in {"-h", "--help"} for argument in arguments):
        print(HELP, end="")
        return 0
    if any(argument in {"-V", "--version"} for argument in arguments):
        print(f"ultrafast {__version__}")
        return 0

    paths, passthrough = _split_arguments(arguments)
    diagnostics, unknown = check_paths(paths)
    for diagnostic in diagnostics:
        print(diagnostic.concise())

    ty_status = _run_ty(unknown, passthrough) if unknown else 0
    return ty_status or bool(diagnostics)


if __name__ == "__main__":
    raise SystemExit(main())
