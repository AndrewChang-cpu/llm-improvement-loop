Lazy `textual.__version__` module attribute

## Module architecture
- Edit `src/textual/__init__.py` and add `tests/test_version.py`; no other files.
- Keep the import block as: stdlib `inspect`; blank line; third-party `rich`; blank line; local `_context`, `_log`, `_typing`.
- Place `__getattr__` between the unchanged `LogCallable` alias and `LoggerError`.
- Use exactly two blank lines around each top-level definition and alias.

## Implementation constraints
- Format with Black 22.10.0, line length 88.
- Remove only the `typing` import of `Callable`.
- Leave all other code unchanged.
- Add no module-level imports; import `version` from `importlib.metadata` inside `__getattr__` only.
- Do not use the `importlib_metadata` backport.

## API contracts
- `__all__`: exactly `log`, `panic`, `__version__`, in that order, keeping the trailing type-ignore comment.
- `__getattr__`: module-level; takes one `str` parameter `name`; returns `str`; one-line docstring "Lazily get the version from whatever API is available."
- `textual.__version__` is computed on every access by `__getattr__`; never cache it in module globals.
- Lookup: import `version` from `importlib.metadata`. On `ImportError` only, import `pkg_resources` and return `.version` of `pkg_resources.get_distribution("textual")`.
- Otherwise return `version("textual")`; let its exceptions propagate unchanged, including `PackageNotFoundError`.
- Never return placeholders such as "unknown" or "0.0.0"; hardcode no version. Installed value for this pyproject is 0.9.1.
- Other names: raise `AttributeError` with message `module 'textual' has no attribute '<name>'`, name in single quotes.
- Support Python 3.7 (`python = ^3.7`) through the `pkg_resources` fallback.

## Test requirements
- Add `tests/test_version.py` with function `test_version`; edit no existing tests.
- Inside the test, import `textual` and assert `textual.__version__` is a `str`.
- Assert it matches PEP 440: optional `v`, epoch, release digits, pre/post/dev segments, `+local`.
