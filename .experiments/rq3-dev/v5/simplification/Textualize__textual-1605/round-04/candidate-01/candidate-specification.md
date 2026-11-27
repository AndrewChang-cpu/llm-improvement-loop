# `textual.__version__`

## Module architecture
- Edit `src/textual/__init__.py`.
- Define `__getattr__` between `LogCallable` alias and `LoggerError`.
- Move `__all__` below the `._context`, `._log`, `._typing` imports.
- Delete the `typing.Callable` import.
- Leave `log`, `panic`, `Logger`, `LoggerError` unchanged.
- Never import `importlib.metadata` at module top; the module must import on Python 3.7.
- No hard-coded version, other mechanism, or new package.

## API contracts
- `__getattr__(name)` returns str.
- `textual.__version__` reads the installed version on each access; no caching.
- Inside the function, use `importlib.metadata.version("textual")`; on ImportError only, use `pkg_resources.get_distribution("textual").version`; other errors propagate.
- Other names raise AttributeError: `module 'textual' has no attribute '<name>'`, using repr for `__name__` and `name`.
- `__all__` entries in order: `log`, `panic`, `__version__`; keep `# type: ignore`.
- `__getattr__` docstring: `Lazily get the version from whatever API is available.`

## Test requirements
- Add tests/test_version.py with one function `test_version`.
- Assert `textual.__version__` is a str matching a PEP 440 public-version regex (re.VERBOSE).
