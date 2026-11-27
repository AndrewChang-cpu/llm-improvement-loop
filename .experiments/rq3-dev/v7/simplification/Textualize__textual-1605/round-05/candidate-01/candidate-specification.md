Lazy `textual.__version__` attribute

## Module architecture
- Edit only `src/textual/__init__.py`; add `tests/test_version.py`.
- Imports: `inspect`, `rich`, `_context`, `_log`, `_typing`.
- Place `__getattr__` between `LogCallable` and `LoggerError`.

## Implementation constraints
- Use Black 22.10.0, line length 88.
- Remove only the `typing.Callable` import.
- Import `version` from `importlib.metadata` inside `__getattr__`, not `importlib_metadata`.

## API contracts
- `__all__` is `log`, `panic`, `__version__`, in order; keep its type-ignore.
- `__getattr__`: `str` to `str`; docstring: "Lazily get the version from whatever API is available."
- Never cache `__version__`; compute it per access.
- On `ImportError` from importing `version` (Python 3.7), return `pkg_resources.get_distribution("textual").version`.
- Otherwise return `version("textual")`; propagate exceptions.
- Never return placeholders like "unknown"; installed value is 0.9.1.
- Other names raise `AttributeError`: `module 'textual' has no attribute '<name>'`.

## Test requirements
- Name the test `test_version`; edit no existing tests.
- Test asserts `textual.__version__` is a `str` matching PEP 440.
