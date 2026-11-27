Lazy `textual.__version__` module attribute

## Module architecture
- Edit only `src/textual/__init__.py` and add `tests/test_version.py`.
- Order import groups: stdlib `inspect`; third-party `rich`; local `_context`, `_log`, `_typing`; one blank line between groups.
- Place `__getattr__` between the unchanged `LogCallable` alias and `LoggerError`, with two blank lines around top-level definitions.

## Implementation constraints
- Format with Black 22.10.0, line length 88.
- Remove only the `Callable` import from `typing`; change nothing else.
- Add no module-level imports. Import `version` from `importlib.metadata` inside `__getattr__` only; do not use the `importlib_metadata` backport.

## API contracts
- `__all__` is exactly `log`, `panic`, `__version__`, in that order, keeping the trailing type-ignore comment.
- `__getattr__` is module-level, takes one `str` parameter `name`, returns `str`, and has the one-line docstring "Lazily get the version from whatever API is available."
- Compute `textual.__version__` on every access; never cache it.
- Lookup: try `version("textual")` from `importlib.metadata`. On `ImportError` only, return `pkg_resources.get_distribution("textual").version`. Let all other exceptions, including `PackageNotFoundError`, propagate unchanged.
- Never return placeholders such as "unknown" or "0.0.0"; hardcode no version. Installed value for this pyproject is 0.9.1.
- Other names: raise `AttributeError` with message `module 'textual' has no attribute '<name>'`.
- Support Python 3.7 (`python = ^3.7`) through the `pkg_resources` fallback.

## Test requirements
- Add `tests/test_version.py` with `test_version`; edit no existing tests.
- Inside it, import `textual` and assert `textual.__version__` is a `str` matching PEP 440: optional `v`, epoch, release digits, pre/post/dev segments, `+local`.
