## API contracts
- Module-level `__getattr__` hook in `src/textual/__init__.py`; PEP 562 mechanism; one `str` parameter `name`; returns `str`.
- When `name` is `__version__`: return the installed `textual` distribution version string.
- Other names: raise `AttributeError`, message `module 'textual' has no attribute '<name>'`.
- Do not assign `__version__` at module level; resolve it only in the hook.
- Lookup: stdlib `importlib.metadata` version lookup for `textual`; on `ImportError`, fall back to `pkg_resources`.
- `pkg_resources` fallback: distribution lookup for `textual`, return its version.
- `PackageNotFoundError` propagates; no sentinel values such as "unknown" or "0.0.0".

## Implementation constraints
- Project declares Python `^3.7`; `importlib.metadata` is absent on 3.7, so the fallback is required.
- Import `importlib.metadata` inside the hook body only; no module-level import.
- Stdlib first; do not import `importlib_metadata`, although it is declared.
- Add no dependencies.

## Module architecture
- Only changed file: `src/textual/__init__.py`.
- Append `"__version__"` after `"panic"` in `__all__`; trailing `# type: ignore` on that line.
- Place the hook after the `LogCallable` alias and before `class LoggerError`.

## Test requirements
- New file `tests/test_version.py`; function `test_version`.
- Asserts `textual.__version__` is `str` and `re.match` succeeds against a PEP 440 regex in `re.VERBOSE` mode.
