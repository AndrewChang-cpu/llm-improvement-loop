Lazy `textual.__version__` module attribute

## Module architecture
- Edit `src/textual/__init__.py`; add `tests/test_version.py`; no other files.
- Import groups: stdlib `inspect`; third-party `rich`; local `_context`, `_log`, `_typing`; one blank line between groups.
- After the `_typing` import: one blank line, `__all__`, two blank lines. Use exactly two blank lines around each top-level definition and alias.
- Order: `LogCallable` alias, two blank lines, `__getattr__`, two blank lines, `LoggerError`.

## Implementation constraints
- Format with Black 22.10.0, line length 88.
- Remove the `Callable` import from `typing`.
- Leave `log`, `panic`, `LogCallable`, `LoggerError`, and other code unchanged.
- Add no module-level imports; import `version` from `importlib.metadata` inside `__getattr__` only.
- Do not use the `importlib_metadata` backport.

## API contracts
- `__all__`: exactly `log`, `panic`, `__version__`, in order, with a trailing type-ignore comment.
- `__getattr__`: module-level; one parameter `name` typed `str`; returns `str`; one-line docstring "Lazily get the version from whatever API is available."
- `textual.__version__` is computed on every access by `__getattr__`; never cached in module globals.
- Lookup: import `version` from `importlib.metadata`; on `ImportError` only, import `pkg_resources` and return `.version` of `pkg_resources.get_distribution("textual")`.
- Otherwise return `version("textual")`; exceptions from it propagate unchanged, including `PackageNotFoundError`.
- Never return placeholders such as "unknown"; hardcode no version (installed: 0.9.1).
- Other names: raise `AttributeError` with message "module 'textual' has no attribute '<name>'".
- Supports Python 3.7 (`python = ^3.7`) through the `pkg_resources` fallback.

## Test requirements
- Add `tests/test_version.py` with function `test_version`; edit no existing tests.
- Inside the test: import `textual`; assert `textual.__version__` is a `str` matching PEP 440 (optional `v`, epoch, dot-separated release digits, optional pre/post/dev, optional `+local`).
