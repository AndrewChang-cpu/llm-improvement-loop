# `textual.__version__`

## Module architecture
- Edit src/textual/__init__.py.
- Define module `__getattr__` between `LogCallable` alias and `LoggerError`.
- Move `__all__` below the `._context`, `._log`, `._typing` imports.
- Delete unused `typing.Callable` import.

## API contracts
- `__getattr__(name)` returns str.
- `textual.__version__` returns the installed version on every access; do not cache.
- Import `version` from `importlib.metadata` inside the function; on ImportError, return `pkg_resources.get_distribution("textual").version`, otherwise `version("textual")`.
- Lookup errors propagate unchanged.
- Other names raise AttributeError: `module 'textual' has no attribute '<name>'`, using repr for `__name__` and `name`.
- `__all__` entries in order: `log`, `panic`, `__version__`; keep the trailing `# type: ignore` comment.

## Implementation constraints
- Never import `importlib.metadata` at module top; the module must import on Python 3.7.
- No hard-coded version, other mechanism, or new package.
- Leave `log`, `panic`, `Logger`, `LoggerError` unchanged.

## Documentation
- `__getattr__` docstring: `Lazily get the version from whatever API is available.`

## Test requirements
- Add tests/test_version.py with one function `test_version`.
- Assert `textual.__version__` is a str matching a PEP 440 public-version regex (re.VERBOSE).
- Do not edit existing tests.
