# `textual.__version__`

## Module architecture
- Edit src/textual/__init__.py.
- Define `__getattr__` between `LogCallable` and `LoggerError`.
- Move `__all__` below the `._context`, `._log`, `._typing` imports.
- Delete unused `typing.Callable` import.

## API contracts
- `__getattr__(name)` returns str; each `textual.__version__` access returns the installed version, uncached.
- Inside the function, use `importlib.metadata.version("textual")`; on ImportError, use `pkg_resources.get_distribution("textual").version`.
- Lookup errors propagate unchanged.
- Other names raise AttributeError: `module 'textual' has no attribute '<name>'`, using repr for `__name__` and `name`.
- `__all__` is `log`, `panic`, `__version__` in order, keeping the `# type: ignore` comment.

## Implementation constraints
- Never import `importlib.metadata` at module top (Python 3.7 compatibility).
- No hard-coded version or new package.
- Leave `log`, `panic`, `Logger`, `LoggerError` unchanged.

## Documentation
- `__getattr__` docstring: `Lazily get the version from whatever API is available.`

## Test requirements
- Add `tests/test_version.py` with one `test_version` function; edit no existing tests.
- Assert `textual.__version__` is a str matching PEP 440 public-version regex.
