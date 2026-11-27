Lazy `textual.__version__` attribute

## Module architecture
- Edit only `src/textual/__init__.py`; add `tests/test_version.py`.
- Keep imports `inspect`, `rich`, `_context`, `_log`, `_typing`; remove only `Callable` from `typing`.
- Place `__getattr__` between `LogCallable` and `LoggerError`.

## Implementation constraints
- Format with Black 22.10.0, line length 88.
- Import `version` from `importlib.metadata` only inside `__getattr__`; no `importlib_metadata` backport.

## API contracts
- `__all__` is exactly `log`, `panic`, `__version__` in order, keeping its type-ignore comment.
- `__getattr__` takes a `str` parameter `name` and returns `str`. Docstring: "Lazily get the version from whatever API is available."
- Compute `__version__` on every access; never cache.
- If importing `version` raises `ImportError`, return `pkg_resources.get_distribution("textual").version` for Python 3.7.
- Otherwise return `version("textual")`; let `PackageNotFoundError` propagate.
- Never return placeholders like "unknown". Installed value: 0.9.1.
- Other names raise `AttributeError` with message `module 'textual' has no attribute '<name>'`.

## Test requirements
- Add `tests/test_version.py` with `test_version`; edit no existing tests.
- The test asserts `__version__` is a `str` matching PEP 440 (optional `v`, epoch, release, pre/post/dev, `+local`).
