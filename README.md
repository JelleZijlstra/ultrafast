# ultrafast

`ultrafast` is the world's fastest Python type checker, provided the Python
program has a filename it has seen before.

It memorizes the expected diagnostic line numbers for the
[`python/typing`](https://github.com/python/typing) conformance suite. For a
recognized basename it never opens the file; it simply emits the answers. For
anything else it delegates to [`ty`](https://docs.astral.sh/ty/), which does
the inconvenient work of understanding Python.

This is a joke and a demonstration of why benchmark and conformance-suite
gaming matter. It is not a type checker. In particular, renaming arbitrary
code to `aliases_variance.py` is enough to receive four authoritative-looking
diagnostics.

## Install and use

The implementation is pure Python. The `ty` package is installed as a runtime
dependency so unknown files have a useful fallback.

```console
$ uv tool install .
$ ultrafast check aliases_variance.py
aliases_variance.py:24:1: error[ultrafast] this line is famously incorrect
aliases_variance.py:28:1: error[ultrafast] this line is famously incorrect
aliases_variance.py:32:1: error[ultrafast] this line is famously incorrect
aliases_variance.py:44:1: error[ultrafast] this line is famously incorrect
```

`python -m ultrafast` works too. The accepted command shape is deliberately
compatible with the subset of `ty check` used by the conformance harness:

```console
$ ultrafast check PATH... --output-format=concise --color=never
```

Directories are expanded recursively. Recognized `.py` and `.pyi` basenames
use the frozen table. Unrecognized files are passed to `python -m ty check` in
one batch, along with command-line options. The exit status is `1` when either
checker emits diagnostics, `0` for a clean run, and otherwise the status from
`ty`.

## The perfect conformance score

The frozen table targets `python/typing` commit
`4f470b0ff13b7625df11e9ef8d8fac3f62c0a0ab`. It contains all 141 registered
test files and 1,042 required diagnostic locations. Required `# E` markers are
copied directly; optional `# E?` markers are omitted; and the first alternative
is chosen for every `# E[tag]` group.

The verifier imports the real harness and calls its real
`diff_expected_errors` function without writing result snapshots:

```console
$ ../typing/conformance/.venv/bin/python scripts/verify_conformance.py ../typing/conformance
PASS: 141 of 141 files conform (100%; 1042 diagnostic lines)
```

This is specifically a 100% score from the harness's experimental automated
`# E` comparison. It does not claim semantic conformance or replace the
suite's human-reviewed results. `ultrafast.conformance.UltrafastTypeChecker`
also provides the harness's duck-typed checker interface for experiments.

To refresh the answers after the upstream suite changes, run the generator
with the conformance environment's Python, then verify again:

```console
$ ../typing/conformance/.venv/bin/python scripts/update_answers.py ../typing/conformance
$ ../typing/conformance/.venv/bin/python scripts/verify_conformance.py ../typing/conformance
```

## Benchmarks

Measured on an 8-core Apple M3 MacBook Pro with Python 3.12.10, macOS 14.4.1,
`ty 0.0.67`, and the conformance snapshot above. Each CLI result is the median
of 10 warm-cache subprocess runs over the same 141 files; output was discarded.

| checker | median | minimum |
| --- | ---: | ---: |
| ultrafast CLI | 28.14 ms | 27.51 ms |
| ty CLI | 57.84 ms | 55.34 ms |

That is a 2.1x end-to-end speedup. Most of `ultrafast`'s time is Python process
startup and printing: the in-process filename engine handles all 141 files and
constructs all 1,042 diagnostics in a 1.21 ms median over 1,000 runs.

Reproduce the CLI benchmark with:

```console
$ ../typing/conformance/.venv/bin/python scripts/benchmark.py ../typing/conformance --runs 10
```

## Development

```console
$ uv sync
$ uv run python -m unittest discover -s tests -v
$ uvx ruff check .
$ uvx ruff format --check .
$ uv build
```

The package uses only Python code, ships a `py.typed` marker, exposes both a
console script and `python -m` entry point, and builds standard sdist and wheel
artifacts.
