Lazy `textual.__version__` attribute from installed distribution metadata

## API contracts
- Module-level `__getattr__` hook in `src/textual/__init__.py` takes one string `name` and returns `str`.
- For `__version__`: return the installed `textual` distribution version from standard library `importlib.metadata` `version("textual")`. Never hard-code it or return fallbacks such as "unknown"; let `PackageNotFoundError` propagate.
- Other names: raise `AttributeError` with message `module 'textual' has no attribute '<name>'`.
- Do not assign `__version__` at import time; the hook is the only source.

## Compatibility
- Declared floor is Python 3.7 (`python = "^3.7"`), where `importlib.metadata` is absent.
- Import standard library `version` lazily inside the hook, catching `ImportError` only. On `ImportError`, return the `version` attribute of `pkg_resources.get_distribution("textual")`.
- Do not use the `importlib_metadata` backport or add dependencies.

## Implementation constraints
- Change only `src/textual/__init__.py`; create no new modules.
- Use only the module-level `__getattr__` mechanism; no class, descriptor, or eager assignment.
- Keep `log`, `panic`, `Logger`, `LoggerError`, and `LogCallable` unchanged, except remove the unused `Callable` import from `typing`.

## Module architecture
- Place the hook after the `LogCallable` alias and before `class LoggerError`.
- Move `__all__` below the import block; list `log`, `panic`, `__version__`, with trailing `# type: ignore` comment.

## Documentation
- Hook docstring: `Lazily get the version from whatever API is available.`
- Add no changelog or docs entry.

## Test requirements
- New file `tests/test_version.py` with function `test_version`.
- Import `textual` inside the function; assert `__version__` is `str` and matches a PEP 440 version regex in verbose mode.
- Do not edit existing tests.
