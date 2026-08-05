"""Adapter for the python/typing conformance harness."""

from __future__ import annotations

import re
from collections.abc import Sequence

from ultrafast import __version__
from ultrafast._checker import diagnostics_for_path


class UltrafastTypeChecker:
    """Implement the duck-typed interface expected by the typing harness."""

    @property
    def name(self) -> str:
        """Return the checker name used for result directories."""
        return "ultrafast"

    def install(self) -> bool:
        """Report success because importing this class is installation enough."""
        return True

    def get_version(self) -> str:
        """Return a stable version string."""
        return f"ultrafast {__version__}"

    def run_tests(self, test_files: Sequence[str]) -> dict[str, str]:
        """Return one concise output block for each recognized test file."""
        return {
            file_name: "".join(
                f"{diagnostic.concise()}\n"
                for diagnostic in diagnostics_for_path(file_name)
            )
            for file_name in test_files
        }

    def parse_errors(self, output: Sequence[str]) -> dict[int, list[str]]:
        """Parse ultrafast's own admirably predictable output."""
        errors: dict[int, list[str]] = {}
        for line in output:
            match = re.match(r"^.+?:(\d+):\d+: error\[", line)
            if match is not None:
                errors.setdefault(int(match.group(1)), []).append(line)
        return errors
