## API contracts
- `__getattr__` in `src/textual/__init__.py` returns `__version__`, propagating `PackageNotFoundError`; others raise `AttributeError`.

## Module architecture
- Insert hook between `LogCallable` and `LoggerError`; export `__version__` in `__all__`, keeping `# type: ignore`.
- `importlib.metadata`, `pkg_resources` fallback on `ImportError`; add no dependencies.

## Test requirements
- `tests/test_version.py` `test_version` asserts `__version__` is PEP 440 `str`.
