Module-level `__version__` attribute for the textual package

## Module architecture
- Edit src/textual/__init__.py; add tests/test_version.py.
- Define module `__getattr__` between the `LogCallable` alias and `LoggerError`.
- Move the `__all__` assignment below the `._context`, `._log`, `._typing` imports.
- Delete the unused `from typing import Callable` import.

## API contracts
- Module `__getattr__(name)` -> str, a PEP 562 hook in textual/__init__.py.
- `textual.__version__` -> str: the installed `textual` distribution version, looked up on each access; no caching.
- Lookup: import `version` from `importlib.metadata` inside the function. If that import raises ImportError, return `pkg_resources.get_distribution("textual").version`; otherwise return `version("textual")`.
- Lookup errors, such as a missing distribution, propagate unchanged; no sentinel like "unknown" or "0.0.0".
- Any other name raises AttributeError: `module 'textual' has no attribute '<name>'`, with `__name__` and `name` quoted as repr.
- `__all__` entries in order: `log`, `panic`, `__version__`; keep the trailing `# type: ignore` comment.

## Implementation constraints
- Import `importlib.metadata` only inside `__getattr__`, never at module top, so the module imports on Python 3.7 (project floor ^3.7, where the `pkg_resources` fallback supplies the version).
- No hard-coded version, other lookup mechanism, or new package or declared dependency.
- Leave `log`, `panic`, `Logger`, `LoggerError` and their behavior unchanged.

## Documentation
- `__getattr__` docstring: `Lazily get the version from whatever API is available.`

## Test requirements
- New file tests/test_version.py with one test function `test_version`.
- Assert `textual.__version__` is a str matching a PEP 440 public-version regex compiled with re.VERBOSE.
- Do not edit existing tests.
