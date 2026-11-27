## API contracts
- Module `__getattr__` in `src/textual/__init__.py` returns installed `__version__`, propagating `PackageNotFoundError`.
- Other names raise `AttributeError`.

## Module architecture
- Insert the hook between `LogCallable` and `LoggerError`; export `__version__` in `__all__`, keeping `# type: ignore`.
- `importlib.metadata` with `pkg_resources` fallback on `ImportError`; add no dependencies.

## Test requirements
- `tests/test_version.py` `test_version` asserts `__version__` is `str` matching PEP 440.
