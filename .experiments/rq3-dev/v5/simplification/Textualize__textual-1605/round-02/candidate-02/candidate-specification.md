`__version__` for the textual package

## Module architecture
- Edit src/textual/__init__.py and add tests/test_version.py.
- Define the module `__getattr__` between the `LogCallable` alias and `LoggerError`.
- Move the `__all__` assignment below the `._context`, `._log`, `._typing` imports.
- Delete the unused `typing.Callable` import.

## API contracts
- Module `__getattr__(name)`: a PEP 562 hook in textual/__init__.py returning str.
- `textual.__version__`: the installed distribution version, read on each access without caching.
- Lookup: inside the function, import `version` from `importlib.metadata`. On ImportError, return `pkg_resources.get_distribution("textual").version`; otherwise return `version("textual")`.
- Any other name: raise AttributeError with message `module 'textual' has no attribute '<name>'`, formatting `__name__` and `name` with repr.
- `__all__` entries in order: `log`, `panic`, `__version__`; keep the trailing `# type: ignore` comment.

## Implementation constraints
- Never import `importlib.metadata` at module top, since Python 3.7 lacks it; the fallback must return a str.
- Use only the lookup above; add no hard-coded version or new package.
- Leave `log`, `panic`, `Logger` and `LoggerError` behavior unchanged.

## Documentation
- `__getattr__` docstring: `Lazily get the version from whatever API is available.`

## Test requirements
- New tests/test_version.py with one function `test_version`.
- Assert `textual.__version__` is a str matching a PEP 440 public-version regex (re.VERBOSE).
- Do not edit existing tests.
