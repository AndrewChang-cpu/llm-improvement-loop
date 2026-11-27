## API contracts
- `__getattr__` in `src/textual/__init__.py` returns installed `__version__`, propagating `PackageNotFoundError`; others raise `AttributeError`.

## Module architecture
- Place the hook before `LoggerError`; export `__version__` in `__all__`, keeping `# type: ignore`.
- `importlib.metadata`, `pkg_resources` fallback on `ImportError`; add no dependencies.

## Test requirements
- `tests/test_version.py` `test_version` asserts `__version__` is `str` matching PEP 440.
