## API contracts
- Module-level `__getattr__` hook (PEP 562) in `src/textual/__init__.py`: takes a name, returns a string.
- For `__version__`, return the installed `textual` distribution version, computed lazily inside the hook, never at import.
- For other names, raise `AttributeError` with message `module 'textual' has no attribute '<name>'`.
- Lookup uses `importlib.metadata`; on `ImportError`, fall back to `pkg_resources`.
- Let `PackageNotFoundError` propagate; do not return sentinel values.

## Implementation constraints
- Project supports Python `^3.7`, which lacks `importlib.metadata`; keep the fallback.
- Import `importlib.metadata` inside the hook body only. Use the standard library; add no dependencies.

## Module architecture
- Change only `src/textual/__init__.py` and add `tests/test_version.py`.
- Append `"__version__"` to `__all__` after `"panic"`, keeping the `# type: ignore` comment.
- Place the hook after the `LogCallable` alias and before the `LoggerError` class.

## Test requirements
- Add function `test_version` in `tests/test_version.py`.
- Assert `textual.__version__` is a `str` matching a PEP 440 regex compiled with `re.VERBOSE`, checked with `re.match`.
