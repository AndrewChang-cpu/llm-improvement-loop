Lazy textual version attribute from installed distribution metadata

## API contracts
- Add a module-level `__getattr__` hook to `src/textual/__init__.py` that takes a name and returns a string.
- For `__version__`, return the installed textual version from the standard `importlib.metadata` lookup, never hard-coded.
- Other names raise `AttributeError` with message `module 'textual' has no attribute '<name>'`.
- Let `PackageNotFoundError` propagate; no fallbacks such as "unknown".
- Do not assign `__version__` at import time.

## Compatibility
- Python 3.7 lacks `importlib.metadata`: import it lazily inside the `__version__` branch, catching only `ImportError`.
- On `ImportError`, return the version from `pkg_resources.get_distribution("textual")`. Add no dependencies.

## Implementation constraints
- Change only `src/textual/__init__.py`; create no modules.
- Leave `log`, `panic`, `Logger`, `LoggerError`, and `LogCallable` unchanged; remove the unused `typing.Callable` import.

## Module architecture
- Place the hook after the `LogCallable` alias and before `LoggerError`.
- Move `__all__` below the imports, listing `log`, `panic`, `__version__` with a trailing `# type: ignore`.

## Documentation
- Hook docstring: `Lazily get the version from whatever API is available.`

## Test requirements
- Add `tests/test_version.py` with `test_version`, importing `textual` inside it.
- Assert `__version__` is a string matching a PEP 440 regex compiled with `re.VERBOSE`. Do not edit existing tests.
