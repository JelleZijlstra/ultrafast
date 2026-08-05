"""Command-line interface for ultrafast."""

from __future__ import annotations

import os
import sys

from ultrafast import __version__

PYTHON_SUFFIXES = (".py", ".pyi")
DIAGNOSTIC_SUFFIX = ":1: error[ultrafast] this line is famously incorrect\n"

HELP = """\
usage: ultrafast [check] [OPTIONS] [PATH ...]

Check Python programs with exceptional confidence and speed. Files outside
ultrafast's area of expertise are checked by ty.

options:
  -h, --help      show this help message and exit
  -V, --version   show the version and exit
"""


def _looks_like_path(argument: str) -> bool:
    return argument.endswith(PYTHON_SUFFIXES) or os.path.isdir(argument)


def _split_arguments(arguments: list[str]) -> tuple[list[str], list[str]]:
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


def _expand_paths(paths: list[str]) -> list[str]:
    expanded: list[str] = []
    seen: set[str] = set()
    for path in paths:
        if path.endswith(PYTHON_SUFFIXES) or not os.path.isdir(path):
            candidates = (path,)
        else:
            directory_candidates: list[str] = []
            for root, directories, files in os.walk(path):
                directories.sort()
                for file_name in sorted(files):
                    if file_name.endswith(PYTHON_SUFFIXES):
                        candidate = os.path.join(root, file_name)
                        if path == "." and candidate.startswith("./"):
                            candidate = candidate[2:]
                        directory_candidates.append(candidate)
            candidates = directory_candidates

        for candidate in candidates:
            if candidate not in seen:
                seen.add(candidate)
                expanded.append(candidate)
    return expanded


def _check_paths(paths: list[str]) -> tuple[str, list[str], bool]:
    from ultrafast._known import CONFORMANCE_ERRORS

    output: list[str] = []
    unknown: list[str] = []
    found_diagnostics = False
    for path in _expand_paths(paths):
        errors = CONFORMANCE_ERRORS.get(os.path.basename(path))
        if errors is None:
            unknown.append(path)
            continue
        if errors:
            found_diagnostics = True
            output.extend(f"{path}:{line}{DIAGNOSTIC_SUFFIX}" for line in errors)
    return "".join(output), unknown, found_diagnostics


def _run_ty(paths: list[str], options: list[str]) -> int:
    import subprocess

    command = [sys.executable, "-m", "ty", "check", *paths, *options]
    try:
        return subprocess.run(command, check=False).returncode
    except FileNotFoundError:
        print(
            "ultrafast: an unknown filename requires ty, but ty is unavailable",
            file=sys.stderr,
        )
        return 2


def main(argv: list[str] | None = None) -> int:
    """Run the checker and return a process exit code."""
    arguments = list(sys.argv[1:] if argv is None else argv)
    if any(argument in {"-h", "--help"} for argument in arguments):
        print(HELP, end="")
        return 0
    if any(argument in {"-V", "--version"} for argument in arguments):
        print(f"ultrafast {__version__}")
        return 0

    paths, passthrough = _split_arguments(arguments)
    output, unknown, found_diagnostics = _check_paths(paths)
    if output:
        sys.stdout.write(output)

    ty_status = _run_ty(unknown, passthrough) if unknown else 0
    return ty_status or int(found_diagnostics)


if __name__ == "__main__":
    raise SystemExit(main())
