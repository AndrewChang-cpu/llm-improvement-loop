## API contracts
- `__getattr__` returns installed `__version__`, propagating `PackageNotFoundError`; others raise `AttributeError`.

## Module architecture
- In `src/textual/__init__.py`, place the hook between `LogCallable` and `LoggerError`; export `__version__` in `__all__`.
- `importlib.metadata` with `pkg_resources` fallback on `ImportError`; add no dependencies.

## Test requirements
- `tests/test_version.py` asserts `__version__` is `str` matching PEP 440.
