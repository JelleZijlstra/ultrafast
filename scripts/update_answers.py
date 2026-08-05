#!/usr/bin/env python3
"""Regenerate the frozen filename oracle from a python/typing checkout."""

from __future__ import annotations

import argparse
import importlib
import subprocess
import sys
import types
from pathlib import Path
from pprint import pformat


def _install_reporting_stub() -> None:
    """Avoid importing optional HTML-report dependencies from the harness."""

    def generate_summary(_root: Path) -> None:
        return None

    reporting = types.ModuleType("reporting")
    reporting.__dict__["generate_summary"] = generate_summary
    sys.modules["reporting"] = reporting


def render_answers(conformance_root: Path) -> str:
    """Render the answer module using the conformance harness's own parser."""
    sys.path.insert(0, str(conformance_root / "src"))
    _install_reporting_stub()
    main_module = importlib.import_module("main")
    test_groups_module = importlib.import_module("test_groups")
    get_expected_errors = main_module.__dict__["get_expected_errors"]
    get_test_cases = test_groups_module.__dict__["get_test_cases"]
    get_test_groups = test_groups_module.__dict__["get_test_groups"]

    answers: dict[str, tuple[int, ...]] = {}
    test_cases = get_test_cases(
        get_test_groups(conformance_root), conformance_root / "tests"
    )
    for test_case in sorted(test_cases):
        expected, groups = get_expected_errors(test_case)
        lines = {line for line, (required, _optional) in expected.items() if required}
        lines.update(group_data[0][0] for group_data in groups.values())
        answers[test_case.name] = tuple(sorted(lines))

    commit = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=conformance_root,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    return (
        f'"""Frozen answers for python/typing conformance commit {commit}."""\n\n'
        "from typing import Final\n\n"
        "# fmt: off\n"
        "CONFORMANCE_ERRORS: Final[dict[str, tuple[int, ...]]] = "
        f"{pformat(answers, width=88, sort_dicts=True)}\n"
        "# fmt: on\n"
    )


def main() -> int:
    """Update the answer module, or check that it is current."""
    parser = argparse.ArgumentParser()
    parser.add_argument("conformance_root", type=Path)
    parser.add_argument("--check", action="store_true")
    arguments = parser.parse_args()

    conformance_root = arguments.conformance_root.resolve()
    destination = (
        Path(__file__).resolve().parent.parent / "src" / "ultrafast" / "_known.py"
    )
    rendered = render_answers(conformance_root)
    if arguments.check:
        if destination.read_text(encoding="utf-8") == rendered:
            print(f"up to date: {destination}")
            return 0
        print(f"stale: {destination}")
        return 1
    destination.write_text(rendered, encoding="utf-8")
    print(f"updated: {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
