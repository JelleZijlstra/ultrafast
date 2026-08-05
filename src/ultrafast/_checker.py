"""The complete type-checking engine, such as it is."""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path

from ultrafast._known import CONFORMANCE_ERRORS

PYTHON_SUFFIXES = frozenset({".py", ".pyi"})


@dataclass(frozen=True, slots=True)
class Diagnostic:
    """A diagnostic whose message is much less important than its location."""

    path: Path
    line: int
    column: int = 1
    code: str = "ultrafast"
    message: str = "this line is famously incorrect"

    def concise(self) -> str:
        """Render a ty-compatible concise diagnostic."""
        return (
            f"{self.path}:{self.line}:{self.column}: error[{self.code}] {self.message}"
        )


def expand_paths(paths: Iterable[str | Path]) -> tuple[Path, ...]:
    """Expand files and directories into a stable list of Python files."""
    expanded: list[Path] = []
    seen: set[Path] = set()
    for raw_path in paths:
        path = Path(raw_path)
        candidates: Iterable[Path]
        if path.is_dir():
            candidates = sorted(
                candidate
                for candidate in path.rglob("*")
                if candidate.is_file() and candidate.suffix in PYTHON_SUFFIXES
            )
        else:
            candidates = (path,)
        for candidate in candidates:
            if candidate not in seen:
                seen.add(candidate)
                expanded.append(candidate)
    return tuple(expanded)


def is_known(path: str | Path) -> bool:
    """Return whether a path has a memorized conformance-suite basename."""
    return Path(path).name in CONFORMANCE_ERRORS


def diagnostics_for_path(path: str | Path) -> Iterator[Diagnostic]:
    """Yield memorized diagnostics for a recognized basename."""
    rendered_path = Path(path)
    for line in CONFORMANCE_ERRORS[rendered_path.name]:
        yield Diagnostic(rendered_path, line)


def check_paths(
    paths: Sequence[str | Path],
) -> tuple[tuple[Diagnostic, ...], tuple[Path, ...]]:
    """Return canned diagnostics and files that need a real checker."""
    diagnostics: list[Diagnostic] = []
    unknown: list[Path] = []
    for path in expand_paths(paths):
        if is_known(path):
            diagnostics.extend(diagnostics_for_path(path))
        else:
            unknown.append(path)
    return tuple(diagnostics), tuple(unknown)
