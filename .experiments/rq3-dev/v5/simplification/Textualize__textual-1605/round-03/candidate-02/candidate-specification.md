# `__version__` for the textual package

## Module architecture
- Changes: src/textual/__init__.py, tests/test_version.py.
- Place `__getattr__` between `LogCallable` and `LoggerError`.
- Move `__all__` below the `._context`, `._log`, `._typing` imports.
- Delete unused `typing.Callable` import.

## API contracts
- `__getattr__` (PEP 562) returns a str.
- `textual.__version__` returns the installed version on each access, uncached.
- Import `version` from `importlib.metadata` lazily; on ImportError, use `pkg_resources` for "textual".
- Lookup errors propagate unchanged.
- Other names raise AttributeError: `module 'textual' has no attribute '<name>'` (`__name__` and `name` via repr).
- `__all__` in order: `log`, `panic`, `__version__`; keep the `# type: ignore` comment.

## Implementation constraints
- Never import `importlib.metadata` at module top: Python 3.7 must import the module, and the fallback must return a str.
- No hard-coded version or new package.
- Leave `log`, `panic`, `Logger`, `LoggerError` unchanged.
- `__getattr__` docstring: `Lazily get the version from whatever API is available.`

## Test requirements
- Add tests/test_version.py with one function `test_version`.
- Assert `textual.__version__` is a str matching a PEP 440 public-version regex (re.VERBOSE).
- Do not edit existing tests.
