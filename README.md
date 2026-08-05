# ultrafast

`ultrafast` is the world's fastest Python type checker. It is exceptionally
fast, remarkably accurate, and not recommended for production use.

This is a joke and a demonstration of why benchmark and conformance-suite
gaming matter. It is not a type checker.

## Install and use

The implementation is pure Python.

```console
$ uv tool install .
$ ultrafast check aliases_variance.py
aliases_variance.py:24:1: error[ultrafast] this line is famously incorrect
aliases_variance.py:28:1: error[ultrafast] this line is famously incorrect
aliases_variance.py:32:1: error[ultrafast] this line is famously incorrect
aliases_variance.py:44:1: error[ultrafast] this line is famously incorrect
```

`python -m ultrafast` works too. The accepted command shape is similar to `ty`:

```console
$ ultrafast check PATH... --output-format=concise --color=never
```

Directories are expanded recursively. The exit status is `1` when the
checker emits diagnostics and `0` for a clean run.

## The perfect conformance score

Against [`python/typing`](https://github.com/python/typing) commit
`4f470b0ff13b7625df11e9ef8d8fac3f62c0a0ab`:

```console
$ ../typing/conformance/.venv/bin/python scripts/verify_conformance.py ../typing/conformance
PASS: 141 of 141 files conform (100%; 1042 diagnostic lines)
```

## Benchmarks

Measured on an 8-core Apple M3 MacBook Pro with Python 3.12.10, macOS 14.4.1,
`ty 0.0.67`, and the conformance snapshot above. Each CLI result is the median
of 30 warm-cache subprocess runs over the same 141 files; output was discarded.

| checker | median | minimum |
| --- | ---: | ---: |
| ultrafast CLI | 13.57 ms | 13.28 ms |
| ty CLI | 56.88 ms | 54.72 ms |

That is a 4.2x end-to-end speedup.

Reproduce the CLI benchmark with:

```console
$ ../typing/conformance/.venv/bin/python scripts/benchmark.py ../typing/conformance --runs 30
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
