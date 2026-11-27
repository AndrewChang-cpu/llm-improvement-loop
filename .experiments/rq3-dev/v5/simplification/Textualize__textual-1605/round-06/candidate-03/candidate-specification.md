## Module architecture
- Edit `src/textual/__init__.py`.
- Define module-level `__getattr__` between `LogCallable` and `LoggerError`.
- Move `__all__` below the `._context`, `._log`, `._typing` imports.
- Delete unused `typing.Callable` import.

## API contracts
- `__getattr__(name)` returns str; `textual.__version__` is not cached.
- Use `importlib.metadata.version("textual")`; on ImportError, fall back to `pkg_resources.get_distribution("textual").version`.
- Only the import is guarded; lookup errors propagate unchanged.
- Other names raise AttributeError: `module 'textual' has no attribute '<name>'`, using repr.
- `__all__` lists `log`, `panic`, `__version__`, with `# type: ignore`.
- Docstring: `Lazily get the version from whatever API is available.`

## Implementation constraints
- Import `importlib.metadata` inside the function (Python 3.7 support).
- No hard-coded version or new package.
- Keep `log`, `panic`, `Logger`, `LoggerError` unchanged.

## Test requirements
- Add `tests/test_version.py` with `test_version`.
- Assert `textual.__version__` is a PEP 440 public-version string.
