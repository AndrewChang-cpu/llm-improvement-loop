## API contracts
- `__getattr__` in `src/textual/__init__.py` returns the installed `__version__`, propagating `PackageNotFoundError`.
- Other names raise `AttributeError` with the standard message.

## Module architecture
- Insert the hook between `LogCallable` and `LoggerError`; add `__version__` to `__all__`, keeping `# type: ignore`.
- Use `importlib.metadata` with `pkg_resources` fallback on `ImportError`; add no dependencies.

## Test requirements
- `tests/test_version.py`: `test_version` asserts `__version__` is a `str` matching the PEP 440 regex.
