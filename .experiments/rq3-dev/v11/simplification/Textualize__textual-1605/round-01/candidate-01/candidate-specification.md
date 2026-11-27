## API contracts
- Module-level `__getattr__` in `src/textual/__init__.py` (PEP 562) taking one `str` parameter `name` and returning `str`.
- For `__version__`, return the installed `textual` distribution version.
- For any other name, raise `AttributeError` with message `module 'textual' has no attribute '<name>'`.
- Do not define `__version__` at module level; resolve it only in the hook.
- Use stdlib `importlib.metadata.version("textual")`; on `ImportError`, fall back to `pkg_resources.get_distribution("textual").version`.
- Let `PackageNotFoundError` propagate; do not return sentinels such as "unknown".

## Implementation constraints
- Project supports Python `^3.7`, where `importlib.metadata` is absent, so the fallback is required.
- Import `importlib.metadata` inside the hook body, not at module level.
- Prefer stdlib over `importlib_metadata`, even though it is declared. Add no dependencies.

## Module architecture
- Only change `src/textual/__init__.py`.
- Append `"__version__"` after `"panic"` in `__all__`, keeping the trailing `# type: ignore`.
- Place the hook after the `LogCallable` alias and before `class LoggerError`.

## Test requirements
- Add `tests/test_version.py` with function `test_version`.
- It asserts `textual.__version__` is a `str` and matches a PEP 440 regex under `re.VERBOSE`.
