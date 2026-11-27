## API contracts
- Module-level `__getattr__` returns a string.
- `__version__` lazily returns the installed version; propagate `PackageNotFoundError`.
- Otherwise raise `AttributeError`: `module 'textual' has no attribute '<name>'`.

## Module architecture
- Edit only `src/textual/__init__.py`: add `"__version__"` to `__all__` after `"panic"`, keep `# type: ignore`.
- Place the hook between `LogCallable` and `LoggerError`.
- Import `importlib.metadata` only inside the hook; on `ImportError`, use `pkg_resources`. Add no dependencies.

## Test requirements
- Add `tests/test_version.py`: `test_version`.
- Assert `textual.__version__` is `str` matching the PEP 440 regex (`re.VERBOSE`, `re.match`).
