Lazy `textual.__version__` module attribute

## Module architecture
- Edit only `src/textual/__init__.py`, and add `tests/test_version.py`.
- Import order: stdlib `inspect`; blank line; third-party `rich`; blank line; local `_context`, `_log`, `_typing`. Remove the `Callable` import from `typing`.
- Place `__all__` after the `_typing` import with one blank line between them, then two blank lines.
- Keep the `LogCallable` alias, `log`, `panic`, `LoggerError`, and other existing code unchanged.
- Use exactly two blank lines around each top-level definition and alias, never three.

## Implementation constraints
- Format with Black 22.10.0, line length 88.
- Add no module-level imports. Import `version` from `importlib.metadata` inside `__getattr__` only.
- Do not use the `importlib_metadata` backport, even though pyproject declares it.
- Support Python 3.7 (`python = ^3.7`) through the `pkg_resources` fallback.

## API contracts
- `__all__`: exactly `log`, `panic`, `__version__`, in that order, with a trailing type-ignore comment.
- `__getattr__`: module-level function taking `name: str` and returning `str`, with the one-line docstring "Lazily get the version from whatever API is available."
- `textual.__version__` is computed on each access by `__getattr__` and never cached in module globals.
- Lookup: return `version("textual")` from `importlib.metadata`. On `ImportError` only, return `pkg_resources.get_distribution("textual").version` instead.
- Exceptions from `version`, including `PackageNotFoundError`, propagate unchanged. Never return a placeholder such as "unknown" or "0.0.0". Installed value is 0.9.1.
- Other names: raise `AttributeError` with message `module 'textual' has no attribute '<name>'`, name in single quotes.

## Test requirements
- Add `tests/test_version.py` with function `test_version`; edit no existing tests.
- Inside the test, import `textual` and assert `textual.__version__` is a `str` matching a PEP 440 pattern: optional `v`, optional epoch, dot-separated release digits, optional pre/post/dev segments, optional `+local`.
