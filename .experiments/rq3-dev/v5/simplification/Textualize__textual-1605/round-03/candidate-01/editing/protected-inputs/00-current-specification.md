# Module-level `__version__` attribute for the textual package

## Module architecture
- Edit src/textual/__init__.py; add tests/test_version.py.
- Define the module `__getattr__` between the `LogCallable` alias and `LoggerError`.
- Move the `__all__` assignment below the `._context`, `._log`, `._typing` imports.
- Delete the unused `typing.Callable` import.

## API contracts
- `__getattr__(name)` (PEP 562) returns str.
- `textual.__version__` returns the installed textual distribution version on every access; do not cache.
- Import `version` from `importlib.metadata` inside the function. On ImportError, return `pkg_resources.get_distribution("textual").version`; otherwise return `version("textual")`.
- Lookup errors propagate unchanged.
- Other names raise AttributeError: `module 'textual' has no attribute '<name>'`, with `__name__` and `name` shown via repr.
- `__all__` entries in order: `log`, `panic`, `__version__`; keep the trailing `# type: ignore` comment.

## Implementation constraints
- Never import `importlib.metadata` at module top: the module must import on Python 3.7, and the fallback must return a str.
- No hard-coded version, other mechanism, or new package.
- Leave `log`, `panic`, `Logger`, `LoggerError` unchanged.

## Documentation
- `__getattr__` docstring: `Lazily get the version from whatever API is available.`

## Test requirements
- New tests/test_version.py with one function `test_version`.
- Assert `textual.__version__` is a str matching a PEP 440 public-version regex compiled with re.VERBOSE.
- Do not edit existing tests.
