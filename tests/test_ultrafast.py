"""Tests for the filename oracle and its command-line behavior."""

from __future__ import annotations

import subprocess
import unittest
from unittest.mock import Mock, patch

from ultrafast._checker import check_paths, is_known
from ultrafast.cli import main
from ultrafast.conformance import UltrafastTypeChecker


class CheckerTests(unittest.TestCase):
    """Exercise known and unknown filename handling."""

    def test_known_file_uses_canned_diagnostics(self) -> None:
        diagnostics, unknown = check_paths(["aliases_variance.py"])
        self.assertEqual([24, 28, 32, 44], [item.line for item in diagnostics])
        self.assertEqual((), unknown)

    def test_zero_diagnostic_file_is_still_known(self) -> None:
        self.assertTrue(is_known("annotations_coroutines.py"))
        self.assertEqual(((), ()), check_paths(["annotations_coroutines.py"]))

    @patch("ultrafast.cli.subprocess.run")
    def test_unknown_file_delegates_to_ty(self, run: Mock) -> None:
        run.return_value = subprocess.CompletedProcess([], 0)
        self.assertEqual(0, main(["check", "brand_new_test.py"]))
        command = run.call_args.args[0]
        self.assertEqual(["-m", "ty", "check"], command[1:4])
        self.assertEqual("brand_new_test.py", command[4])

    def test_harness_parser(self) -> None:
        checker = UltrafastTypeChecker()
        output = checker.run_tests(["aliases_variance.py"])["aliases_variance.py"]
        self.assertEqual(
            {24, 28, 32, 44}, set(checker.parse_errors(output.splitlines()))
        )

    def test_frozen_suite_size(self) -> None:
        from ultrafast._known import CONFORMANCE_ERRORS

        self.assertEqual(141, len(CONFORMANCE_ERRORS))
        self.assertEqual(1_042, sum(map(len, CONFORMANCE_ERRORS.values())))


if __name__ == "__main__":
    unittest.main()
