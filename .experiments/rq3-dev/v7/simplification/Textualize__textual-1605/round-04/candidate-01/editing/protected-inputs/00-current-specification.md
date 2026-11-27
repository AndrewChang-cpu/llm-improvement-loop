Lazy `textual.__version__` attribute

## Module architecture
- Edit only `src/textual/__init__.py`; add `tests/test_version.py`.
- Imports: stdlib `inspect`; `rich`; local `_context`, `_log`, `_typing`.
- Place `__getattr__` between `LogCallable` and `LoggerError`, with two blank lines around top-level definitions.

## Implementation constraints
- Format with Black 22.10.0, line length 88.
- Remove only the `Callable` import from `typing`.
- Import `version` from `importlib.metadata` inside `__getattr__` only; no `importlib_metadata` backport.

## API contracts
- `__all__` is exactly `log`, `panic`, `__version__` in order, keeping its trailing type-ignore comment.
- `__getattr__` takes a `str` parameter `name`, returns `str`, with docstring "Lazily get the version from whatever API is available."
- Compute `__version__` on every access; never cache it.
- If importing `version` raises `ImportError`, return `pkg_resources.get_distribution("textual").version`, supporting Python 3.7.
- Otherwise return `version("textual")`; let exceptions such as `PackageNotFoundError` propagate.
- Never return placeholders such as "unknown" or "0.0.0". Installed value: 0.9.1.
- Other names raise `AttributeError` with message `module 'textual' has no attribute '<name>'`.

## Test requirements
- Add `tests/test_version.py` with function `test_version`; edit no existing tests.
- The test imports `textual` and asserts `__version__` is a `str` matching PEP 440 (optional `v`, epoch, release, pre/post/dev, `+local`).
