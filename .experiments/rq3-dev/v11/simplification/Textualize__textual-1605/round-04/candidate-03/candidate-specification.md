## API contracts
- Module-level `__getattr__` (PEP 562) in `src/textual/__init__.py` takes a name, returns a string.
- For `__version__`, return installed `textual` version, looked up lazily, never at import.
- Let `PackageNotFoundError` propagate; return no sentinels.
- Otherwise raise `AttributeError` with message `module 'textual' has no attribute '<name>'`.

## Implementation constraints
- Python `^3.7` lacks `importlib.metadata`; on `ImportError`, use `pkg_resources`.
- Import `importlib.metadata` only inside the hook. Add no dependencies.

## Module architecture
- Change only `src/textual/__init__.py`.
- Append `"__version__"` to `__all__` after `"panic"`, keeping `# type: ignore`.
- Place the hook between `LogCallable` alias and `class LoggerError`.

## Test requirements
- Add `tests/test_version.py` with `test_version`.
- Assert `textual.__version__` is `str` and matches PEP 440 regex, compiled with `re.VERBOSE`, using `re.match`.
