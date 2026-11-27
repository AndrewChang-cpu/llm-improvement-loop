Lazy `textual.__version__` attribute from installed distribution metadata

## API contracts
- Module-level `__getattr__` hook in `src/textual/__init__.py`; takes string `name`, returns `str`.
- For `name == "__version__"`: return the installed `textual` distribution version via stdlib `importlib.metadata` `version("textual")`. Never hard-code it.
- Other names: raise `AttributeError` with message `module 'textual' has no attribute '<name>'`.
- Let `PackageNotFoundError` propagate. Never return fallbacks such as "unknown" or "0.0.0".
- Do not assign `__version__` at import time.

## Compatibility
- Python 3.7 is the declared floor (`python = "^3.7"`, 3.7 classifier, CI matrix); `importlib.metadata` is absent there.
- Import stdlib `version` lazily inside the `__version__` branch, catching `ImportError` only.
- On `ImportError`, return the `version` attribute of `pkg_resources.get_distribution("textual")`.
- Do not use the `importlib_metadata` backport or add dependencies.

## Implementation constraints
- Change only `src/textual/__init__.py`; create no new modules.
- Use module-level `__getattr__`; no class, descriptor, or eager assignment.
- Keep `log`, `panic`, `Logger`, `LoggerError`, and the `LogCallable` string alias unchanged; remove the unused `Callable` import from `typing`.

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
