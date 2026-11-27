## API contracts
- `__getattr__` in `src/textual/__init__.py` takes a name, returns a string.
- `__version__` returns the installed version, never at import; `PackageNotFoundError` propagates.
- Other names raise `AttributeError`: `module 'textual' has no attribute '<name>'`.

## Module architecture
- Change only `src/textual/__init__.py`: hook goes between `LogCallable` alias and `class LoggerError`; append `"__version__"` to `__all__` after `"panic"`, keeping `# type: ignore`.
- On `ImportError`, use `pkg_resources`; import `importlib.metadata` only inside the hook; add no dependencies.

## Test requirements
- Add `tests/test_version.py` with `test_version`, asserting `textual.__version__` is `str` and matches a PEP 440 regex under `re.VERBOSE` with `re.match`.
