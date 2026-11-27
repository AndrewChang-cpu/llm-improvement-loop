Lazy `textual.__version__` module attribute

## Module architecture
- Edit only `src/textual/__init__.py`; add `tests/test_version.py`.
- Import groups: stdlib `inspect`; `rich`; local `_context`, `_log`, `_typing`.
- Place `__getattr__` between the unchanged `LogCallable` alias and `LoggerError`.
- Use PEP 8 blank-line spacing around top-level definitions and aliases.

## Implementation constraints
- Format with Black 22.10.0, line length 88.
- Remove only the `Callable` import from `typing`; leave other code unchanged.
- Import `version` from `importlib.metadata` inside `__getattr__`; no backport package.

## API contracts
- `__all__` is exactly `log`, `panic`, `__version__`, in that order, keeping its type-ignore comment.
- `__getattr__` takes one `str` parameter `name`, returns `str`, and has docstring "Lazily get the version from whatever API is available."
- Compute `__version__` on every access; never cache it.
- Lookup (pseudocode): on `ImportError` importing `version`, return `pkg_resources.get_distribution("textual").version` for Python 3.7; otherwise return `version("textual")`, letting exceptions like `PackageNotFoundError` propagate.
- Never return placeholders such as "unknown" or "0.0.0". Installed value: 0.9.1.
- Other names raise `AttributeError` with message `module 'textual' has no attribute '<name>'`.

## Test requirements
- Add `tests/test_version.py` containing `test_version`; edit no existing tests.
- The test asserts `__version__` is a `str` matching PEP 440: optional `v`, epoch, release digits, pre/post/dev segments, `+local`.
