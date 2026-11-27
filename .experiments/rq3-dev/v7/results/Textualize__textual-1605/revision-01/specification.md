Lazy `textual.__version__` module attribute

## Module architecture
- Edit only `src/textual/__init__.py`.
- Move `__all__` from line 9 to directly after the `from ._typing import TypeAlias` line, and set it to `__all__ = ["log", "panic", "__version__"]  # type: ignore`.
- Add module-level `__getattr__(name)` after the `LogCallable` alias line, before `LoggerError`.

## Implementation constraints
- Remove `from typing import Callable`; keep `LogCallable: TypeAlias = "Callable"` unchanged.
- Add no module-level imports; import `version` from stdlib `importlib.metadata` lazily inside `__getattr__`.
- Do not use the `importlib_metadata` backport, although pyproject declares it.
- Leave `log`, `panic`, `LoggerError`, and all other existing code unchanged.

## API contracts
- `__version__` returns `str`, computed on every access by `__getattr__`; not cached in module globals.
- Lookup: try importing `version` from `importlib.metadata`; on `ImportError` only, `import pkg_resources` and return `pkg_resources.get_distribution("textual").version`.
- Otherwise return `version("textual")`; errors from that call propagate unchanged.
- Missing distribution: do not catch `PackageNotFoundError`; never return a placeholder such as "unknown" or "0.0.0".
- Value is the installed `textual` distribution version (0.9.1 for this pyproject); hardcode no version.
- Any other name: raise `AttributeError` with message `module 'textual' has no attribute '<name>'`.
- Python 3.7 is supported (pyproject `^3.7`); the fallback must make `textual.__version__` work there.

## Test requirements
- Add `tests/test_version.py` with function `test_version`; edit no existing tests.
- Inside the test, import `textual`, then assert `textual.__version__` is a `str`.
- Assert the string matches a PEP 440 pattern: optional `v`, optional epoch, dot-separated release digits, optional pre/post/dev segments, optional `+local`.
