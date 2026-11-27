## API contracts
- Module-level `__getattr__` hook in `src/textual/__init__.py` (PEP 562); takes one `str` parameter `name`; returns `str`.
- For `__version__`: return the installed `textual` distribution version.
- For other names: raise `AttributeError` with message `module 'textual' has no attribute '<name>'`.
- Do not define `__version__` at module level.
- Lookup order: `importlib.metadata.version`; on `ImportError`, fall back to `pkg_resources.get_distribution`.
- Let `PackageNotFoundError` propagate; no sentinel values.

## Implementation constraints
- Project supports Python `^3.7`, where `importlib.metadata` is absent; the fallback is required.
- Import `importlib.metadata` inside the hook only.
- Use stdlib first; do not import `importlib_metadata`. Add no dependencies.

## Module architecture
- Only changed source file: `src/textual/__init__.py`.
- Append `"__version__"` after `"panic"` in `__all__`, keeping the trailing `# type: ignore`.
- Place the hook after the `LogCallable` alias and before `class LoggerError`.

## Test requirements
- New file `tests/test_version.py` with function `test_version`.
- Assert `textual.__version__` is a `str` and matches a PEP 440 regex under `re.VERBOSE`.
