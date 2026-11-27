# AppSyncResolver exception handlers

## API contracts
- `AppSyncResolver` gains public method `exception_handler`. Its parameter `exc_class` accepts one exception type or a list of types, and it returns a decorator.
- The decorator registers the decorated function for each given type, returns the function unchanged, and performs no type validation. Re-registering a type replaces its handler.
- The registry is instance attribute `_exception_handlers`, a mapping from exception type to handler, created empty in `AppSyncResolver.__init__`.
- Private method `_lookup_exception_handler` takes one exception type, walks its method resolution order, and returns the first registered handler or None.
- A handler is called with the exception instance as its only positional argument. Its return value becomes the whole `resolve()` result, unwrapped.

## Workflows
1. `resolve()` sets `lambda_context` on the instance and on `Router`, as today, before the try block.
2. Inside one try block, `resolve()` parses the event (a list means batch) and dispatches to the existing batch or single path.
3. If an exception escapes that block, look up a handler by the exception's type. If one is found, return its value, skipping `clear_context`. Otherwise re-raise the original exception.
4. Handled errors include event parsing errors, the "No resolver found" ValueError, ResolverNotFoundError, InvalidBatchResponse, resolver body errors, and async batch-run errors.
5. Batch with `aggregate=False` and `raise_on_error=False`, sync or async: failed items become None as today, and handlers are not invoked.
6. Async single resolvers are not handled; the coroutine is returned unexecuted, as today.
7. An exception raised inside a handler is not caught again and leaves `resolve()`.
8. Successful results keep the existing coroutine check and `clear_context()` call.

## Implementation constraints
- Put the handling only in `resolve()`, around the existing dispatch. Add no handler code to any helper.
- Leave `_call_single_resolver`, `_call_sync_batch_resolver`, `_call_async_batch_resolver`, and `_call_batch_resolver` unchanged.
- Initialize `_exception_handlers` after `super().__init__()` and context setup.
- Implement `exception_handler` and `_lookup_exception_handler` the way `ApiGatewayResolver` does: per-instance dict, decorator, and `__mro__` walk. Do not extract a shared base class.
- The list branch of the registration function ends with the comment `# pragma: no cover`, as `ApiGatewayResolver.exception_handler` does.
- Add no logging, imports, or dependencies. Format with black (line length 120) and check with ruff using the repository's ruff.toml.

## Module architecture
- `aws_lambda_powertools/event_handler/appsync.py`: registry initialization, `exception_handler`, `_lookup_exception_handler`, and the `resolve()` change.
- Do not edit `aws_lambda_powertools/event_handler/graphql_appsync/router.py` or register handlers on the shared Router.

## Documentation
- `exception_handler` and `_lookup_exception_handler` use numpy-style docstrings with Parameters and Returns sections. The `exception_handler` summary reads: "A decorator function that registers a handler for one or more exception types."
- In `docs/core/event_handler/appsync.md`, add a `### Exception handling` section directly before `### Batch processing`, containing in order:
  - "You can use **`exception_handler`** decorator with any Python exception. This allows you to handle a common exception outside your resolver, for example validation errors."
  - "The `exception_handler` function also supports passing a list of exception types you wish to handle with one handler."
  - A fenced block with info string `python hl_lines="5-7 11" title="Exception handling"` whose only content is the include `--8<-- "examples/event_handler_graphql/src/exception_handling_graphql.py"`.
  - A `???+ warning` admonition reading "This is not supported when using async single resolvers."
- Create `examples/event_handler_graphql/src/exception_handling_graphql.py` with 17 lines:
  1. Line 1 imports only `AppSyncResolver` from `aws_lambda_powertools.event_handler`.
  2. Line 3 creates `app` as an `AppSyncResolver`.
  3. Line 6 registers a `ValueError` handler through `app.exception_handler`. Line 7 defines `handle_value_error` with parameter `ex` annotated `ValueError`. Line 8 returns a dict with "message" set to "error".
  4. Line 11 registers `create_something` through `app.resolver` for field name "createSomething". Line 12 defines it with no parameters. Line 13 raises `ValueError("Raising an exception")`.
  5. Line 16 defines `lambda_handler` with unannotated parameters `event` and `context`, returning `app.resolve(event, context)`.
  - Lines 2, 4, 5, 9, 10, 14, and 15 are blank.
- Do not edit `CHANGELOG.md`.

## Test requirements
- Environment fact: the registry stores resolver functions unwrapped. Single resolvers receive the event's arguments as keyword arguments; `aggregate=False` batch resolvers receive keyword `event` plus those arguments. Resolver parameters must accept these.
- In `tests/functional/event_handler/required_dependencies/appsync/test_appsync_single_resolvers.py`, append `test_exception_handler_with_single_resolver`:
  - Load `appSyncDirectResolver.json` with `load_event`. Its arguments are `{"id": "my identifier"}` and its field is `createSomething`.
  - Register a `ValueError` handler returning a dict with "message" set to "error". Register a `createSomething` resolver with only parameter `id` annotated `str` that raises ValueError.
  - Call the app with the event and an empty dict as context. Assert `result["message"] == "error"`.
- In `test_appsync_batch_resolvers.py` in the same directory, append two tests. Both use three events: typeName Query, fieldName and info.fieldName `listLocations`, parentTypeName Post, empty arguments, and source ids "1", "2", and [3, 4].
  - Each registers the `ValueError` handler before its batch resolver.
  - Each registers a `listLocations` batch resolver with `aggregate=False`, whose only parameter `event` is annotated `AppSyncResolverEvent`, and which raises ValueError.
  - `test_exception_handler_with_batch_resolver_and_raise_exception` uses `raise_on_error=True` and asserts `result["message"] == "error"`.
  - `test_exception_handler_with_batch_resolver_and_no_raise_exception` uses `raise_on_error=False` and asserts `result == [None, None, None]`.
- Use GIVEN/WHEN/THEN comments and `# noqa AA03 VNE003` on resolver definitions, as neighboring tests do.
- Do not create a new test module. Only append the tests listed above.
