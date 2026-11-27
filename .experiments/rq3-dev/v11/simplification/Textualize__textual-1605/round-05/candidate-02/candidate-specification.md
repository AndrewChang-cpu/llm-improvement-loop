## API contracts
- Module-level `__getattr__` (PEP 562) in `src/textual/__init__.py` takes a name, returns a string.
- `__version__`: lazily return installed `textual` version, never at import; let `PackageNotFoundError` propagate.
- Otherwise raise `AttributeError`: `module 'textual' has no attribute '<name>'`.

## Module architecture
- Edit only `src/textual/__init__.py`: append `"__version__"` to `__all__` after `"panic"`, keeping `# type: ignore`.
- Place the hook between the `LogCallable` alias and `class LoggerError`.
- Import `importlib.metadata` only inside the hook; on `ImportError` (Python 3.7) fall back to `pkg_resources`. Add no dependencies.

## Test requirements
- Add `tests/test_version.py` with `test_version`.
- Assert `textual.__version__` is `str` and matches a PEP 440 regex with `re.VERBOSE`, via `re.match`.
