# AppSyncResolver exception handlers

## API contracts
- `AppSyncResolver` gains the public method `exception_handler`. Its single parameter `exc_class` accepts one exception type or a list of exception types. It returns a decorator.
- The decorator registers the decorated function for each given type, returns that function unchanged, and does no type validation. Registering a type again replaces its handler.
- The registry is an instance mapping from exception type to handler, created empty in `AppSyncResolver.__init__`.
- The private method `_lookup_exception_handler` takes an exception type, walks its method resolution order, and returns the first registered handler, or None.
- A handler is called with the exception instance as its only positional argument.
- When a handler handles an error, its return value becomes the entire result of `resolve()`. It is not wrapped in a list and not checked as a batch response.

## Workflows
1. `resolve()` sets `lambda_context` on the instance and on `Router`, as today, before any handler logic.
2. Inside one try block, `resolve()` parses the event (a list as batch events, otherwise a single event) and dispatches to the existing batch or single path.
3. An exception from that block is looked up by its type. If a handler matches, return the handler's value immediately, skipping `clear_context`. If none matches, re-raise.
4. Routed to handlers: event parsing errors, "No resolver found" ValueError, ResolverNotFoundError, InvalidBatchResponse, resolver body errors, and errors escaping the async batch run.
5. Batch with `aggregate=False` and `raise_on_error=False`, sync or async: failed items become None as today; handlers are not invoked.
6. Async single resolvers are not handled: the coroutine is returned unexecuted, as today.
7. An exception raised by a handler propagates unchanged.
8. Successful results keep the existing coroutine check and `clear_context` call after the try block.

## Implementation constraints
- Put the handling only in `resolve()`, around the existing batch and single dispatch. Do not add handler code to any helper.
- Leave `_call_single_resolver`, `_call_sync_batch_resolver`, `_call_async_batch_resolver`, and `_call_batch_resolver` unchanged.
- Keep the single resolver invocation a direct call that unpacks the event's arguments as keyword arguments. Do not pass them through a new helper: a GraphQL argument named `func` or `self` would collide with that helper's parameters and raise TypeError.
- Initialize the registry after the existing `super().__init__()` call and context setup.
- Copy the registration and lookup pattern of `ApiGatewayResolver` (`exception_handler`, `_lookup_exception_handler`, `_exception_handlers`) onto `AppSyncResolver`. Do not extract a shared base class.
- The branch of the registration function that handles a list of types ends with the comment `# pragma: no cover`, as `ApiGatewayResolver.exception_handler` does.
- Add no logging, imports, or dependencies. Format with black at line length 120 and check with ruff; both tools also cover `examples/`.

## Module architecture
- `aws_lambda_powertools/event_handler/appsync.py`: registry initialization, `exception_handler`, `_lookup_exception_handler`, and the `resolve()` change, all on `AppSyncResolver`.
- Do not edit `aws_lambda_powertools/event_handler/graphql_appsync/router.py`. Do not register handlers on the shared Router or merge them in `include_router`.
- Documentation and example files are listed under Documentation.

## Documentation
- `exception_handler` and `_lookup_exception_handler` use numpy-style docstrings with Parameters and Returns sections, as neighboring methods do. The `exception_handler` summary reads: "A decorator function that registers a handler for one or more exception types."
- In `docs/core/event_handler/appsync.md`, add `### Exception handling` directly before `### Batch processing`.
  - Sentence 1: "You can use **`exception_handler`** decorator with any Python exception. This allows you to handle a common exception outside your resolver, for example validation errors."
  - Sentence 2: "The `exception_handler` function also supports passing a list of exception types you wish to handle with one handler."
  - A python fenced block titled "Exception handling" with `hl_lines="5-7 11"`, containing only the `--8<--` include of `examples/event_handler_graphql/src/exception_handling_graphql.py`.
  - A `???+ warning` admonition with the indented text "This is not supported when using async single resolvers."
- Create `examples/event_handler_graphql/src/exception_handling_graphql.py` with these lines, top to bottom:
  1. One import of `AppSyncResolver` from `aws_lambda_powertools.event_handler`. Add no other import, and no typing import.
  2. Line 2 blank; line 3 `app = AppSyncResolver()`; lines 4 and 5 blank.
  3. Line 6 `@app.exception_handler(ValueError)`; line 7 defines `handle_value_error` with one parameter `ex` annotated `ValueError`; line 8 returns `{"message": "error"}`.
  4. Lines 9 and 10 blank; line 11 `@app.resolver(field_name="createSomething")`; line 12 defines `create_something` with no parameters; line 13 raises ValueError.
  5. Lines 14 and 15 blank; line 16 defines `lambda_handler(event, context)` with unannotated parameters and returns `app.resolve(event, context)`.
  - Every top-level definition is separated from the line before it by exactly two blank lines.
  - With this layout, `hl_lines="5-7 11"` highlights the handler decorator and the resolver decorator.
- Do not edit `CHANGELOG.md`.

## Test requirements
- In `tests/functional/event_handler/required_dependencies/appsync/test_appsync_single_resolvers.py`, append `test_exception_handler_with_single_resolver`. Load the existing `appSyncDirectResolver.json` event with `load_event`. Assert `result["message"] == "error"`.
- In `test_appsync_batch_resolvers.py` in the same directory, append `test_exception_handler_with_batch_resolver_and_raise_exception`. Use three batch events for `Query.listLocations` and a batch resolver with `raise_on_error=True, aggregate=False` that raises ValueError. Assert `result["message"] == "error"`.
- Append `test_exception_handler_with_batch_resolver_and_no_raise_exception`. Use the same events with `raise_on_error=False, aggregate=False`. Assert `result == [None, None, None]`.
- Use GIVEN/WHEN/THEN comments and `# noqa AA03 VNE003` on resolver definitions, as neighboring tests do.
- Do not create a new test module or modify existing tests.
