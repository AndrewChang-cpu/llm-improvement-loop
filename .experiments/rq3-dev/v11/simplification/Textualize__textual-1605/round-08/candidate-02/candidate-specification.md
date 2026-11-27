## API contracts
- `__getattr__` in `src/textual/__init__.py` returns installed `__version__`, propagating `PackageNotFoundError`; others raise `AttributeError`.

## Module architecture
- Insert `__getattr__` between `LogCallable` and `LoggerError`; export `__version__` via `__all__`, keeping `# type: ignore`.
- Use `importlib.metadata` with `pkg_resources` fallback on `ImportError`; add no dependencies.

## Test requirements
- `tests/test_version.py`: `test_version` asserts `__version__` is a `str` matching PEP 440.
