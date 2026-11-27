# `textual.__version__` attribute

## Module architecture
- Edit src/textual/__init__.py; add tests/test_version.py.
- Define `__getattr__` between the `LogCallable` alias and `LoggerError`.
- Move `__all__` below the `._context`, `._log`, `._typing` imports.
- Delete unused `typing.Callable` import.

## API contracts
- `__getattr__(name)` (PEP 562) returns str.
- `__version__` returns the installed textual version on every access; do not cache.
- Inside `__getattr__`, import `version` from `importlib.metadata`; on ImportError return `pkg_resources.get_distribution("textual").version`, otherwise `version("textual")`.
- Lookup errors propagate unchanged.
- Other names raise AttributeError: `module 'textual' has no attribute '<name>'`, with `__name__` and `name` shown via repr.
- `__all__` is `log`, `panic`, `__version__` in that order, keeping the `# type: ignore` comment.

## Implementation constraints
- Never import `importlib.metadata` at module top; Python 3.7 must still import the module.
- No hard-coded version, other mechanism, or new package.
- Leave `log`, `panic`, `Logger`, `LoggerError` unchanged.

## Documentation
- `__getattr__` docstring: `Lazily get the version from whatever API is available.`

## Test requirements
- New tests/test_version.py with one function `test_version`.
- Assert `textual.__version__` is a str matching a PEP 440 public-version regex compiled with re.VERBOSE.
- Leave existing tests unchanged.
