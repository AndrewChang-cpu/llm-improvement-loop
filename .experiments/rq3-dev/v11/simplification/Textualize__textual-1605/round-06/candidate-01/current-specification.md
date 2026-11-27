## API contracts
- Module-level `__getattr__` in `src/textual/__init__.py` returns a string.
- For `__version__`, lazily return the installed version; propagate `PackageNotFoundError`.
- Otherwise raise `AttributeError`: `module 'textual' has no attribute '<name>'`.

## Module architecture
- Edit only `src/textual/__init__.py`: append `"__version__"` to `__all__` after `"panic"`, keeping `# type: ignore`.
- Place the hook between `LogCallable` and `LoggerError`.
- Python `^3.7` lacks `importlib.metadata`; on `ImportError`, use `pkg_resources`. Import `importlib.metadata` only inside the hook; add no dependencies.

## Test requirements
- Add `tests/test_version.py` with `test_version`.
- Assert `textual.__version__` is `str` and matches the PEP 440 regex (`re.VERBOSE`, `re.match`).
