Lazy textual version attribute from installed distribution metadata

## API contracts
- Module-level `__getattr__` hook in `src/textual/__init__.py` takes a name and returns a string.
- For `__version__`, return the installed textual distribution version via the standard `importlib.metadata` lookup. Never hard-code it or return fallbacks such as "unknown".
- Let `PackageNotFoundError` propagate.
- Other names: raise `AttributeError` with message `module 'textual' has no attribute '<name>'`.
- Do not assign `__version__` at import time.

## Compatibility
- Python 3.7 lacks `importlib.metadata`. Import the standard lookup lazily inside the `__version__` branch, catching `ImportError` only.
- On `ImportError`, return the version of `pkg_resources.get_distribution("textual")`.
- Add no backports or dependencies.

## Implementation constraints
- Change only `src/textual/__init__.py`; create no modules.
- Keep `log`, `panic`, `Logger`, `LoggerError`, and the `LogCallable` alias unchanged; remove the unused `typing.Callable` import.

## Module architecture
- Place the hook after the `LogCallable` alias and before `LoggerError`.
- Move `__all__` below the imports, listing `log`, `panic`, `__version__` with a trailing `# type: ignore`.

## Documentation
- Hook docstring: `Lazily get the version from whatever API is available.`
- Add no changelog entry.

## Test requirements
- Add `tests/test_version.py` with `test_version`, importing `textual` inside the function.
- Assert `__version__` is a string matching a PEP 440 regex compiled with `re.VERBOSE`.
- Do not edit existing tests.
