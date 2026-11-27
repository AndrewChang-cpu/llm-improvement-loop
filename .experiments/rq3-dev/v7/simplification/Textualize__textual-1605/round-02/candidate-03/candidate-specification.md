Lazy `textual.__version__` module attribute

## Module architecture
- Edit only `src/textual/__init__.py` and add `tests/test_version.py`.
- Keep import groups: stdlib `inspect`; third-party `rich`; local `_context`, `_log`, `_typing`, each separated by a blank line.
- Place `__getattr__` between the unchanged `LogCallable` alias and `LoggerError`.
- Use two blank lines around top-level definitions.

## Implementation constraints
- Format with Black 22.10.0, line length 88.
- Remove only the `Callable` import from `typing`; leave other code unchanged.
- Add no module-level imports; import `version` from `importlib.metadata` inside `__getattr__` only.
- Do not use the `importlib_metadata` backport.

## API contracts
- `__all__` is exactly `log`, `panic`, `__version__`, in that order, keeping the trailing type-ignore comment.
- `__getattr__` is module-level, takes one `str` parameter `name`, returns `str`, and has the one-line docstring "Lazily get the version from whatever API is available."
- Compute `textual.__version__` on every access; never cache it in module globals.
- Return `version("textual")`. On `ImportError` only, import `pkg_resources` and return `pkg_resources.get_distribution("textual").version` for Python 3.7 (`python = ^3.7`).
- Propagate other exceptions unchanged, including `PackageNotFoundError`. Never return placeholders such as "unknown" or "0.0.0". Installed value: 0.9.1.
- Any other name raises `AttributeError` with message `module 'textual' has no attribute '<name>'`.

## Test requirements
- Add `tests/test_version.py` with function `test_version`; edit no existing tests.
- Inside the test, import `textual`, assert `textual.__version__` is a `str`, and assert it matches PEP 440: optional `v`, epoch, release digits, pre/post/dev segments, `+local`.
