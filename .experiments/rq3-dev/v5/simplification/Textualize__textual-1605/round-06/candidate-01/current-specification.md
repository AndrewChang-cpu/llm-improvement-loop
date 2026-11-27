## Module architecture
- Edit src/textual/__init__.py.
- Define `__getattr__` between `LogCallable` and `LoggerError`.
- Move `__all__` below the `._context`, `._log`, `._typing` imports.
- Delete unused `typing.Callable` import.

## API contracts
- `__getattr__(name)` returns str; `textual.__version__` returns the installed version, uncached.
- Use `importlib.metadata.version("textual")`; on ImportError, use `pkg_resources.get_distribution("textual").version`.
- Lookup errors propagate unchanged.
- Other names raise AttributeError `module 'textual' has no attribute '<name>'`, using repr for `__name__` and `name`.
- `__all__` lists `log`, `panic`, `__version__` in order, with `# type: ignore`.
- `__getattr__` docstring: `Lazily get the version from whatever API is available.`

## Implementation constraints
- Import `importlib.metadata` inside the function for Python 3.7.
- No hard-coded version or new package.
- Keep `log`, `panic`, `Logger`, `LoggerError` unchanged.

## Test requirements
- Add `tests/test_version.py` with `test_version`.
- Assert `textual.__version__` is a str matching PEP 440 public-version format.
