Module-level `__version__` attribute for the textual package

## Module architecture
- Edit src/textual/__init__.py; add tests/test_version.py.
- Define the module `__getattr__` between the `LogCallable` alias and `LoggerError`.
- Move the `__all__` assignment below the `._context`, `._log`, `._typing` imports.
- Delete the unused `from typing import Callable` import.

## API contracts
- Module `__getattr__(name)` -> str, a PEP 562 module attribute hook in textual/__init__.py.
- `textual.__version__` -> str: version of the installed `textual` distribution, looked up on each access; no import-time lookup, no caching.
- Lookup: `version` from `importlib.metadata`, imported inside the function. If that import raises ImportError, return `pkg_resources.get_distribution("textual").version`. Otherwise return `version("textual")`.
- Lookup errors (e.g. distribution not installed) propagate unchanged; no sentinel such as "unknown" or "0.0.0".
- Any other name: raise AttributeError with message `module 'textual' has no attribute '<name>'`, using `__name__` and `name` quoted as repr.
- `__all__` entries in order: `log`, `panic`, `__version__`; keep the trailing `# type: ignore` comment on the assignment.

## Implementation constraints
- Import `importlib.metadata` inside `__getattr__`, never at module top; the module must import on Python 3.7.
- Use only the stdlib-first, `pkg_resources`-fallback lookup; no hard-coded version string, no other lookup mechanism, no new package.
- Leave `log`, `panic`, `Logger`, `LoggerError` and their behavior unchanged.

## Dependencies
- The `importlib.metadata` import is guarded by an ImportError fallback to `pkg_resources`; no new declared dependency.

## Compatibility
- Project floor is Python ^3.7 (pyproject). `importlib.metadata` is absent on 3.7, so `textual.__version__` must return a str there through the fallback.

## Documentation
- `__getattr__` docstring: `Lazily get the version from whatever API is available.`

## Test requirements
- New file tests/test_version.py with one test function `test_version`.
- Assert `textual.__version__` is a str and matches a PEP 440 public-version regex compiled with re.VERBOSE.
- Do not edit existing tests.
