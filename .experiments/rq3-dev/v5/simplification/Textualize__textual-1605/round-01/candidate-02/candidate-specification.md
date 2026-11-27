Module-level `__version__` attribute for the textual package

## Module architecture
- Edit src/textual/__init__.py; add tests/test_version.py.
- Put `__getattr__` between the `LogCallable` alias and `LoggerError`.
- Move the `__all__` assignment below the `._context`, `._log`, `._typing` imports.
- Delete the unused `from typing import Callable` import.

## API contracts
- Module `__getattr__(name)` -> str, a PEP 562 attribute hook.
- `textual.__version__` -> str: the installed `textual` distribution version, looked up on each access; no caching.
- Lookup: import `version` from `importlib.metadata` inside the function. If that import fails with ImportError, return `pkg_resources.get_distribution("textual").version`; otherwise return `version("textual")`.
- Lookup errors propagate unchanged; no sentinel such as "unknown".
- Any other name: raise AttributeError with message `module 'textual' has no attribute '<name>'`, with `__name__` and `name` shown via repr.
- `__all__` entries in order: `log`, `panic`, `__version__`; keep the trailing `# type: ignore` comment.

## Implementation constraints
- Import `importlib.metadata` only inside `__getattr__`, never at module top; the module must import on Python 3.7.
- Use only this lookup; no hard-coded version or new package.
- Leave `log`, `panic`, `Logger`, `LoggerError` and their behavior unchanged.

## Dependencies
- No new declared dependency.

## Compatibility
- Project floor is Python ^3.7; the fallback must return a str there.

## Documentation
- `__getattr__` docstring: `Lazily get the version from whatever API is available.`

## Test requirements
- New file tests/test_version.py with one function `test_version`.
- Assert `textual.__version__` is a str matching a PEP 440 public-version regex compiled with re.VERBOSE.
- Do not edit existing tests.
