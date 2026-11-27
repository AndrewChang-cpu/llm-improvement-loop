## API contracts
- Module-level `__getattr__` in `src/textual/__init__.py` (PEP 562) takes a name and returns a string.
- For `__version__`, return the installed `textual` distribution version, looked up only when accessed, never at import time.
- Let `PackageNotFoundError` propagate; do not return sentinel values.
- For any other name, raise `AttributeError` with message `module 'textual' has no attribute '<name>'`.

## Implementation constraints
- Python `^3.7` lacks `importlib.metadata`; fall back to `pkg_resources` on `ImportError`.
- Import `importlib.metadata` inside the hook body only. Use stdlib; add no dependencies.

## Module architecture
- Change only `src/textual/__init__.py`.
- Append `"__version__"` to `__all__` after `"panic"`, keeping `# type: ignore`.
- Place the hook after the `LogCallable` alias and before `class LoggerError`.

## Test requirements
- Add `tests/test_version.py` with `test_version`.
- Assert `textual.__version__` is `str` and matches a PEP 440 regex, compiled with `re.VERBOSE`, via `re.match`.
