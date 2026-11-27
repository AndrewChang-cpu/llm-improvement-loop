## API contracts
- Module-level `__getattr__` in `src/textual/__init__.py` (PEP 562) accepting `name: str` and returning `str`.
- `__version__` returns the installed `textual` version, resolved only inside the hook.
- Other names raise `AttributeError` with message `module 'textual' has no attribute '<name>'`.
- Lookup uses `importlib.metadata`; on `ImportError`, fall back to `pkg_resources`.
- Let `PackageNotFoundError` propagate; never substitute sentinel values.

## Implementation constraints
- Python `^3.7` lacks `importlib.metadata`, so the fallback is required.
- Import `importlib.metadata` only inside the hook; use stdlib, adding no dependencies.

## Module architecture
- Only change `src/textual/__init__.py`.
- Append `"__version__"` to `__all__` after `"panic"`, keeping the trailing `# type: ignore`.
- Place the hook after the `LogCallable` alias and before `class LoggerError`.

## Test requirements
- New file `tests/test_version.py` with function `test_version`.
- Assert `textual.__version__` is `str` matching a PEP 440 regex compiled with `re.VERBOSE` via `re.match`.
