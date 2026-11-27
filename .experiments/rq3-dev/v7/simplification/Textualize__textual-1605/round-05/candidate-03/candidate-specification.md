Lazy `textual.__version__` attribute

## Module architecture
- Edit only `src/textual/__init__.py`; add `tests/test_version.py`.
- Imports: stdlib `inspect`; `rich`; local `_context`, `_log`, `_typing`.
- Place `__getattr__` between `LogCallable` and `LoggerError`.

## Implementation constraints
- Format with Black 22.10.0, line length 88.
- Remove only the `Callable` import from `typing`.
- Import `version` from `importlib.metadata` inside `__getattr__`, not `importlib_metadata`.

## API contracts
- `__all__`: `log`, `panic`, `__version__`, in order; keep its type-ignore comment.
- `__getattr__`: `str` to `str`, docstring "Lazily get the version from whatever API is available."
- Never cache `__version__`; compute it per access.
- On `ImportError` (Python 3.7), return `pkg_resources.get_distribution("textual").version`.
- Otherwise return `version("textual")`; let exceptions propagate.
- Never return placeholders such as "unknown"; installed value is 0.9.1.
- Other names raise `AttributeError`: `module 'textual' has no attribute '<name>'`.

## Test requirements
- Add `test_version`; edit no existing tests.
- It imports `textual` and asserts `__version__` is a `str` matching PEP 440.
