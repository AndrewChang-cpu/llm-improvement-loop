## API contracts
- `__getattr__` in `src/textual/__init__.py` returns installed version for `__version__`, propagating `PackageNotFoundError`.
- Other names raise `AttributeError`: `module 'textual' has no attribute '<name>'`.

## Module architecture
- Insert hook between `LogCallable` and `LoggerError`; append `"__version__"` to `__all__`, keeping `# type: ignore`.
- Import `importlib.metadata` in the hook, falling back to `pkg_resources` on `ImportError`.

## Test requirements
- `test_version` in `tests/test_version.py` asserts `__version__` is a `str` matching PEP 440 regex (`re.VERBOSE`, `re.match`).
