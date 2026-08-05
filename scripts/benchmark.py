#!/usr/bin/env python3
"""Benchmark ultrafast against ty on the typing conformance suite."""

from __future__ import annotations

import argparse
import os
import statistics
import subprocess
import sys
import time
from collections.abc import Mapping, Sequence
from pathlib import Path


def measure(
    command: Sequence[str],
    *,
    cwd: Path,
    runs: int,
    env: Mapping[str, str] | None = None,
) -> list[float]:
    """Return wall-clock timings for successful-or-diagnostic subprocesses."""
    timings: list[float] = []
    for _ in range(runs):
        start = time.perf_counter()
        process = subprocess.run(
            command,
            cwd=cwd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
            env=env,
        )
        elapsed = time.perf_counter() - start
        if process.returncode not in {0, 1}:
            raise RuntimeError(
                f"command failed with status {process.returncode}: {command}"
            )
        timings.append(elapsed)
    return timings


def summarize(name: str, timings: Sequence[float]) -> None:
    """Print a compact timing summary."""
    print(
        f"{name}: median={statistics.median(timings) * 1_000:.2f} ms "
        f"min={min(timings) * 1_000:.2f} ms runs={len(timings)}"
    )


def measure_engine(test_files: Sequence[str], *, runs: int = 1_000) -> list[float]:
    """Measure the in-process lookup engine without interpreter startup."""
    from ultrafast._checker import check_paths

    timings: list[float] = []
    for _ in range(runs):
        start = time.perf_counter()
        check_paths(test_files)
        timings.append(time.perf_counter() - start)
    return timings


def main() -> int:
    """Benchmark cold CLI invocations over all conformance test files."""
    parser = argparse.ArgumentParser()
    parser.add_argument("conformance_root", type=Path)
    parser.add_argument("--runs", type=int, default=10)
    arguments = parser.parse_args()

    project_root = Path(__file__).resolve().parent.parent
    conformance_root = arguments.conformance_root.resolve()
    tests_root = conformance_root / "tests"
    sys.path.insert(0, str(project_root / "src"))

    from ultrafast._known import CONFORMANCE_ERRORS

    test_files = sorted(CONFORMANCE_ERRORS)
    python = conformance_root / ".venv" / "bin" / "python"
    if not python.exists():
        python = Path(sys.executable)

    ultrafast_command = [
        str(python),
        "-m",
        "ultrafast",
        "check",
        *test_files,
        "--output-format=concise",
        "--color=never",
    ]
    ty_command = [
        str(python),
        "-m",
        "ty",
        "check",
        *test_files,
        "--output-format=concise",
        "--color=never",
        f"--config-file={tests_root / 'ty.toml'}",
    ]
    ultrafast_env = os.environ.copy()
    python_path = str(project_root / "src")
    if existing_python_path := ultrafast_env.get("PYTHONPATH"):
        python_path = f"{python_path}{os.pathsep}{existing_python_path}"
    ultrafast_env["PYTHONPATH"] = python_path

    # Warm filesystem and import caches once before collecting samples.
    measure(ultrafast_command, cwd=tests_root, runs=1, env=ultrafast_env)
    measure(ty_command, cwd=tests_root, runs=1)
    ultrafast_times = measure(
        ultrafast_command,
        cwd=tests_root,
        runs=arguments.runs,
        env=ultrafast_env,
    )
    ty_times = measure(ty_command, cwd=tests_root, runs=arguments.runs)
    engine_times = measure_engine(test_files)
    summarize("ultrafast", ultrafast_times)
    summarize("ty", ty_times)
    summarize("ultrafast engine", engine_times)
    print(
        "speedup: "
        f"{statistics.median(ty_times) / statistics.median(ultrafast_times):.1f}x"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
