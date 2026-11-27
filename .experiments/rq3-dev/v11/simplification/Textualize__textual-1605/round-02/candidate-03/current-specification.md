## API contracts
- Module-level `__getattr__` in `src/textual/__init__.py` (PEP 562); takes `name: str`, returns `str`.
- `__version__`: return the installed `textual` distribution version.
- Other names: raise `AttributeError` with message `module 'textual' has no attribute '<name>'`.
- Resolve `__version__` only inside the hook, never at module level.
- Lookup: `importlib.metadata`; on `ImportError`, fall back to `pkg_resources`.
- Let `PackageNotFoundError` propagate; no sentinel values such as "unknown".

## Implementation constraints
- Project supports Python `^3.7`, which lacks `importlib.metadata`, so the fallback is required.
- Import `importlib.metadata` inside the hook body only.
- Use stdlib first; do not import `importlib_metadata`. Add no dependencies.

## Module architecture
- Only changed file: `src/textual/__init__.py`; no other source changes.
- Append `"__version__"` after `"panic"` in `__all__`, keeping the trailing `# type: ignore`.
- Place the hook after the `LogCallable` alias and before `class LoggerError`.

## Test requirements
- New file `tests/test_version.py`, function `test_version`.
- Assert `textual.__version__` is `str` and matches a PEP 440 regex compiled with `re.VERBOSE` via `re.match`.
