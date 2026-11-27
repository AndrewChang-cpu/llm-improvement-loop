Lazy `textual.__version__` module attribute

## Module architecture
- Edit only `src/textual/__init__.py` and add `tests/test_version.py`.
- Import block: stdlib `inspect`; `rich`; local `_context`, `_log`, `_typing`, with blank lines between groups.
- Place `__getattr__` between the unchanged `LogCallable` alias and `LoggerError`.
- Use two blank lines around top-level definitions and aliases.

## Implementation constraints
- Format with Black 22.10.0, line length 88.
- Remove only the `typing` import of `Callable`; leave other code unchanged.
- Import `version` from `importlib.metadata` inside `__getattr__` only; no `importlib_metadata` backport.

## API contracts
- `__all__` is exactly `log`, `panic`, `__version__` in order, keeping its trailing type-ignore comment.
- `__getattr__` takes one `str` parameter `name`, returns `str`, and has docstring "Lazily get the version from whatever API is available."
- `__version__` is computed on every access; never cache it in module globals.
- Lookup: if importing `version` raises `ImportError`, return `pkg_resources.get_distribution("textual").version`, supporting Python 3.7 (`python = ^3.7`).
- Otherwise return `version("textual")`, letting exceptions such as `PackageNotFoundError` propagate unchanged.
- Never return placeholders like "unknown" or "0.0.0"; hardcode no version. Installed value: 0.9.1.
- Other names: raise `AttributeError` with message `module 'textual' has no attribute '<name>'`, name in single quotes.

## Test requirements
- Add `tests/test_version.py` with function `test_version`; edit no existing tests.
- The test imports `textual` and asserts `__version__` is a `str` matching PEP 440: optional `v`, epoch, release digits, pre/post/dev segments, `+local`.
