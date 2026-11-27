Lazy `textual.__version__` module attribute

## Module architecture
- Edit `src/textual/__init__.py`; add `tests/test_version.py`; no other files.
- Import block: stdlib `inspect`, blank line, third-party `rich`, blank line, local `_context`, `_log`, `_typing`; no other blank lines.
- One blank line after the `_typing` import, then the `__all__` line, then two blank lines.
- Keep the `LogCallable` alias line unchanged, then two blank lines, then `__getattr__`, two blank lines, then `LoggerError`.
- Exactly two blank lines around each top-level definition and alias; never three.

## Implementation constraints
- Format with Black 22.10.0 (pre-commit hook), line length 88.
- Remove the `typing` import of `Callable`; keep the `LogCallable` alias line unchanged.
- Keep `log`, `panic`, `LoggerError`, and all other existing code unchanged.
- Add no module-level imports; import `version` from `importlib.metadata` inside `__getattr__` only.
- Do not use the `importlib_metadata` backport, although pyproject declares it.

## API contracts
- `__all__`: exactly `log`, `panic`, `__version__`, in that order, with a trailing type-ignore comment.
- `__getattr__`: module-level function; one parameter `name` annotated `str`; returns `str`; one-line docstring "Lazily get the version from whatever API is available."
- `textual.__version__`: computed on each access by `__getattr__`; never cached in module globals.
- Lookup: import `version` from `importlib.metadata`; on `ImportError` only, import `pkg_resources` and return `.version` of `pkg_resources.get_distribution("textual")`.
- Otherwise return `version("textual")`; exceptions from it propagate unchanged, including `PackageNotFoundError`.
- Never return a placeholder such as "unknown" or "0.0.0"; hardcode no version. Installed value is 0.9.1 for this pyproject.
- Other names: raise `AttributeError` with message `module 'textual' has no attribute '<name>'`, name in single quotes.
- Supports Python 3.7 (`python = ^3.7`) through the `pkg_resources` fallback.

## Test requirements
- Add `tests/test_version.py` with function `test_version`; edit no existing tests.
- Inside the test: import `textual`; assert `textual.__version__` is a `str`.
- Assert it matches a PEP 440 pattern: optional `v`, optional epoch, dot-separated release digits, optional pre/post/dev segments, optional `+local`.
