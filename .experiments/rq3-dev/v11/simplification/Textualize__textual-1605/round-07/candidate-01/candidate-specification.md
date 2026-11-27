## API contracts
- `__getattr__` in `src/textual/__init__.py` returns installed `__version__`, propagating `PackageNotFoundError`.
- Other names raise `AttributeError` (`module 'textual' has no attribute '<name>'`).

## Module architecture
- Insert between `LogCallable` and `LoggerError`; append `"__version__"` to `__all__` after `"panic"`, keeping `# type: ignore`.
- Use `importlib.metadata`, falling back to `pkg_resources` on `ImportError`; add no dependencies.

## Test requirements
- Add `tests/test_version.py`: `test_version` asserts `__version__` is a `str` matching PEP 440 (`re.VERBOSE`, `re.match`).
