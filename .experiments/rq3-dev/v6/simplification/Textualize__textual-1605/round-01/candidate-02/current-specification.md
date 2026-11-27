Lazy `textual.__version__` attribute from installed distribution metadata

## API contracts
- Module-level `__getattr__` hook in `src/textual/__init__.py`; takes one string parameter `name`, returns `str`.
- For `name == "__version__"`: return the installed `textual` distribution version via stdlib `importlib.metadata` `version("textual")`; never hard-code it.
- Other names: raise `AttributeError` with message `module 'textual' has no attribute '<name>'`, where `<name>` is the requested name.
- Do not catch `PackageNotFoundError`; let it propagate. Never return a fallback string such as "unknown" or "0.0.0".
- Do not assign `__version__` at import time; the hook is the only source.

## Compatibility
- Declared floor is Python 3.7 (`python = "^3.7"`, 3.7 classifier, CI matrix includes 3.7); stdlib `importlib.metadata` is absent there.
- In the `__version__` branch, import stdlib `version` lazily inside the hook, catching `ImportError` only.
- On `ImportError`, return the `version` attribute of `pkg_resources.get_distribution("textual")`.
- Do not use the `importlib_metadata` backport or add dependencies.

## Implementation constraints
- Change only `src/textual/__init__.py`; create no new modules.
- Use the module-level `__getattr__` mechanism; no class, descriptor, or eager assignment.
- Keep `log`, `panic`, `Logger`, `LoggerError`, and `LogCallable` unchanged.
- Remove the unused `Callable` import from `typing`; keep the `LogCallable` string alias.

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
