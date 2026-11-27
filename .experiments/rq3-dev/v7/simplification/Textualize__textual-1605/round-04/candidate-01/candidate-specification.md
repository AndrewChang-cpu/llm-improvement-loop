Lazy `textual.__version__` attribute

## Module architecture
- Edit only `src/textual/__init__.py`; add `tests/test_version.py`.
- Imports: stdlib `inspect`, `rich`, local `_context`, `_log`, `_typing`.
- Place `__getattr__` between `LogCallable` and `LoggerError`.

## Implementation constraints
- Format with Black 22.10.0, line length 88.
- Remove only the `Callable` import from `typing`.
- Import `version` from `importlib.metadata` inside `__getattr__`; no backport.

## API contracts
- `__all__` is `log`, `panic`, `__version__`, in order, keeping its type-ignore comment.
- `__getattr__` takes a `str` `name`, returns `str`, docstring "Lazily get the version from whatever API is available."
- Compute `__version__` on every access; never cache.
- If importing `version` raises `ImportError`, return `pkg_resources.get_distribution("textual").version`.
- Otherwise return `version("textual")`; let exceptions such as `PackageNotFoundError` propagate.
- Never return placeholders such as "unknown". Installed value: 0.9.1.
- Other names raise `AttributeError`: "module 'textual' has no attribute '<name>'".

## Test requirements
- Add `test_version` in `tests/test_version.py`; edit no existing tests.
- Assert `__version__` is a `str` matching PEP 440 (optional `v`, epoch, release, pre/post/dev, `+local`).
