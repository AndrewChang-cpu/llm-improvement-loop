## Module architecture
- Edit `src/textual/__init__.py`: define `__getattr__` between `LogCallable` and `LoggerError`.
- Move `__all__` below the `._context`, `._log`, `._typing` imports.
- Delete unused `typing.Callable` import.

## API contracts
- `__getattr__(name)` returns str; `textual.__version__` returns the installed version, uncached.
- Use `importlib.metadata.version("textual")`; on ImportError, use `pkg_resources.get_distribution("textual").version`.
- Lookup errors propagate unchanged.
- Other names raise AttributeError `module 'textual' has no attribute '<name>'`, using repr for `__name__` and `name`.
- `__all__` lists `log`, `panic`, `__version__` in order, with `# type: ignore`.
- Docstring of `__getattr__`: `Lazily get the version from whatever API is available.`

## Implementation constraints
- Import `importlib.metadata` inside the function for Python 3.7.
- Hard-code no version or package; keep `log`, `panic`, `Logger`, `LoggerError` unchanged.

## Test requirements
- Add `tests/test_version.py`: `test_version` asserts `textual.__version__` is a str in PEP 440 public-version format.
