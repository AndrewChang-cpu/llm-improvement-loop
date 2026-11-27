## API contracts
- `__getattr__` in `src/textual/__init__.py` returns the installed version for `__version__`, propagating `PackageNotFoundError`.
- Other names: raise `AttributeError` with `module 'textual' has no attribute '<name>'`.

## Module architecture
- Insert the hook between `LogCallable` and `LoggerError`; append `"__version__"` to `__all__` after `"panic"`, keeping `# type: ignore`.
- Import `importlib.metadata` inside the hook, with `pkg_resources` fallback on `ImportError`; add no dependencies.

## Test requirements
- Add `tests/test_version.py`: `test_version` asserts `__version__` is a `str` matching the PEP 440 regex (`re.VERBOSE`, `re.match`).
