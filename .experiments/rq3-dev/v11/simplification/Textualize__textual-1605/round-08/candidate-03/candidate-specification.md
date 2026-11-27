## API contracts
`__getattr__` in `src/textual/__init__.py` returns installed `__version__`, propagating `PackageNotFoundError`; other names raise `AttributeError`.

## Module architecture
Place the hook between `LogCallable` and `LoggerError`; export `__version__` in `__all__` with `# type: ignore`.
Use `importlib.metadata`, falling back to `pkg_resources` on `ImportError`; add no dependencies.

## Test requirements
`tests/test_version.py`: `test_version` asserts `__version__` is a `str` matching the PEP 440 regex.
