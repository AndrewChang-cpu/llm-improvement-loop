## Module architecture
- Define `__getattr__` in src/textual/__init__.py between `LogCallable` and `LoggerError`.
- Move `__all__` below the `._context`, `._log`, `._typing` imports.
- Delete unused `typing.Callable` import.

## API contracts
- `__getattr__(name)` returns the installed version as str, uncached.
- Use `importlib.metadata.version("textual")`; on ImportError, use `pkg_resources.get_distribution("textual").version`.
- Lookup errors propagate.
- Other names raise AttributeError `module 'textual' has no attribute '<name>'`, using repr.
- `__all__` lists `log`, `panic`, `__version__` in order, with `# type: ignore`.
- Docstring: `Lazily get the version from whatever API is available.`

## Implementation constraints
- Import `importlib.metadata` inside the function (Python 3.7).
- No hard-coded version or package.
- Leave other exports unchanged.

## Test requirements
- Add `test_version` to `tests/test_version.py`, asserting `__version__` is a PEP 440 str.
