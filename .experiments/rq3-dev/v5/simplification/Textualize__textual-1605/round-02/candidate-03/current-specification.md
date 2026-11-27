Module-level `__version__` attribute for the textual package

## Module architecture
- Edit src/textual/__init__.py and add tests/test_version.py.
- Define the module `__getattr__` between the `LogCallable` alias and `LoggerError`.
- Move the `__all__` assignment below the `._context`, `._log`, `._typing` imports.
- Delete the unused `typing.Callable` import.

## API contracts
- Module `__getattr__(name)` -> str, a PEP 562 hook in textual/__init__.py.
- `textual.__version__` -> str: the installed `textual` distribution version, looked up on every access; no caching.
- Lookup: import `version` from `importlib.metadata` inside the function. If that import raises ImportError, return `pkg_resources.get_distribution("textual").version`; otherwise return `version("textual")`.
- Lookup errors propagate unchanged; no sentinel values.
- Any other name: raise AttributeError with message `module 'textual' has no attribute '<name>'`, with `__name__` and `name` formatted via repr.
- `__all__` entries in order: `log`, `panic`, `__version__`; keep the trailing `# type: ignore` comment.

## Implementation constraints
- Never import `importlib.metadata` at module top; the module must import on Python 3.7.
- Use only the lookup above: no hard-coded version, other mechanism, or new package.
- Leave `log`, `panic`, `Logger`, `LoggerError` and their behavior unchanged.

## Compatibility
- Project floor is Python ^3.7 (pyproject); `importlib.metadata` is absent there, so the fallback must return a str.

## Documentation
- `__getattr__` docstring: `Lazily get the version from whatever API is available.`

## Test requirements
- New tests/test_version.py with one function `test_version`.
- Assert `textual.__version__` is a str matching a PEP 440 public-version regex compiled with re.VERBOSE.
- Do not edit existing tests.
