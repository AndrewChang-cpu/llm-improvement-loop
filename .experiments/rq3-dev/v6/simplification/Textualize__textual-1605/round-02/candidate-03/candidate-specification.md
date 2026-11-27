Lazy textual.__version__ attribute from installed distribution metadata

## API contracts
- Module-level `__getattr__` in `src/textual/__init__.py` taking string `name`, returning `str`.
- For `__version__`: return the installed `textual` distribution version from stdlib `importlib.metadata` `version("textual")`. Never hard-code it.
- Other names: raise `AttributeError` with message `module 'textual' has no attribute '<name>'`.
- Let `PackageNotFoundError` propagate; no fallbacks such as "unknown" or "0.0.0".
- Do not assign `__version__` at import time.

## Compatibility
- Python 3.7 is the floor, where `importlib.metadata` is absent.
- Import `version` lazily inside the `__version__` branch, catching `ImportError` only.
- On `ImportError`, return the `version` attribute of `pkg_resources.get_distribution("textual")`.
- Do not add dependencies such as the `importlib_metadata` backport.

## Implementation constraints
- Change only `src/textual/__init__.py`; create no new modules.
- Keep `log`, `panic`, `Logger`, `LoggerError`, and the `LogCallable` alias unchanged; remove the unused `Callable` import from `typing`.

## Module architecture
- Place the hook after the `LogCallable` alias and before `class LoggerError`.
- Move `__all__` below the import block, listing `log`, `panic`, `__version__` with trailing `# type: ignore`.

## Documentation
- Hook docstring: `Lazily get the version from whatever API is available.`
- Add no changelog or docs entry.

## Test requirements
- New file `tests/test_version.py` with function `test_version`.
- Import `textual` inside the function; assert `__version__` is `str` matching a PEP 440 version regex in verbose mode.
- Do not edit existing tests.
