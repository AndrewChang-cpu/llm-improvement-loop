## API contracts
- Module-level `__getattr__` (PEP 562) in `src/textual/__init__.py` takes a name, returns a string.
- For `__version__`, lazily return installed `textual` version (never at import); let `PackageNotFoundError` propagate.
- Otherwise raise `AttributeError`: `module 'textual' has no attribute '<name>'`.

## Module architecture
- Change only `src/textual/__init__.py`: append `"__version__"` to `__all__` after `"panic"`, keeping `# type: ignore`.
- Place the hook between `LogCallable` alias and `class LoggerError`.
- Python `^3.7` lacks `importlib.metadata`; on `ImportError`, use `pkg_resources`. Import `importlib.metadata` only inside the hook; add no dependencies.

## Test requirements
- Add `tests/test_version.py` with `test_version`.
- Assert `textual.__version__` is `str` and matches PEP 440 regex compiled with `re.VERBOSE` via `re.match`.
