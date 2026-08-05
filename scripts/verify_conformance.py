#!/usr/bin/env python3
"""Score ultrafast with an adjacent python/typing conformance harness."""

from __future__ import annotations

import argparse
import importlib
import os
import sys
import types
from pathlib import Path


def _install_reporting_stub() -> None:
    """Avoid importing optional HTML-report dependencies from the harness."""

    def generate_summary(_root: Path) -> None:
        return None

    reporting = types.ModuleType("reporting")
    reporting.__dict__["generate_summary"] = generate_summary
    sys.modules["reporting"] = reporting


def main() -> int:
    """Run the harness's exact automated diff over every registered test."""
    parser = argparse.ArgumentParser()
    parser.add_argument("conformance_root", type=Path)
    arguments = parser.parse_args()

    project_root = Path(__file__).resolve().parent.parent
    conformance_root = arguments.conformance_root.resolve()
    sys.path[:0] = [str(project_root / "src"), str(conformance_root / "src")]
    _install_reporting_stub()

    from ultrafast.conformance import UltrafastTypeChecker

    main_module = importlib.import_module("main")
    test_groups_module = importlib.import_module("test_groups")
    diff_expected_errors = main_module.__dict__["diff_expected_errors"]
    get_test_cases = test_groups_module.__dict__["get_test_cases"]
    get_test_groups = test_groups_module.__dict__["get_test_groups"]

    checker = UltrafastTypeChecker()
    test_cases = get_test_cases(
        get_test_groups(conformance_root), conformance_root / "tests"
    )
    old_cwd = Path.cwd()
    failures: list[tuple[str, str]] = []
    try:
        os.chdir(conformance_root / "tests")
        outputs = checker.run_tests([test_case.name for test_case in test_cases])
        for test_case in test_cases:
            difference = diff_expected_errors(
                checker, test_case, outputs.get(test_case.name, ""), ()
            )
            if difference:
                failures.append((test_case.name, difference))
    finally:
        os.chdir(old_cwd)

    if failures:
        for file_name, difference in failures:
            print(f"{file_name}:\n{difference}", end="")
        print(f"FAIL: {len(failures)} of {len(test_cases)} files failed")
        return 1

    diagnostic_count = sum(
        len(checker.parse_errors(output.splitlines())) for output in outputs.values()
    )
    print(
        f"PASS: {len(test_cases)} of {len(test_cases)} files conform "
        f"(100%; {diagnostic_count} diagnostic lines)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
