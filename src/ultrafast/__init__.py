"""An exceptionally confident filename-based Python type checker."""

__all__ = ["Diagnostic", "check_paths"]
__version__ = "0.1.0"


def __getattr__(name: str) -> object:
    """Load the library API only when it is requested."""
    if name not in __all__:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

    from ultrafast._checker import Diagnostic, check_paths

    value = {"Diagnostic": Diagnostic, "check_paths": check_paths}[name]
    globals()[name] = value
    return value
