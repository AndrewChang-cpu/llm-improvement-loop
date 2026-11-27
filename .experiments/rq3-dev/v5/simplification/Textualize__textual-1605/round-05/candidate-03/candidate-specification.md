## Module architecture
- In src/textual/__init__.py, define module `__getattr__` between `LogCallable` and `LoggerError`.
- Move `__all__` below the `._context`, `._log`, `._typing` imports.
- Delete unused `typing.Callable` import.

## API contracts
- `__getattr__(name)` returns str; docstring `Lazily get the version from whatever API is available.`
- Serve only `__version__`, computed uncached on each access.
- Use `version("textual")` from `importlib.metadata`; on ImportError, use `pkg_resources.get_distribution("textual").version`.
- Lookup errors propagate unchanged.
- Other names raise AttributeError `module 'textual' has no attribute '<name>'`, repr-formatting `__name__` and `name`.
- `__all__` lists `log`, `panic`, `__version__` in order, keeping the `# type: ignore` comment.

## Implementation constraints
- Import `importlib.metadata` inside the function for Python 3.7 compatibility.
- Leave other members unchanged.

## Test requirements
- Add `tests/test_version.py` with function `test_version`.
- Assert `textual.__version__` is a str matching a PEP 440 public-version regex.
