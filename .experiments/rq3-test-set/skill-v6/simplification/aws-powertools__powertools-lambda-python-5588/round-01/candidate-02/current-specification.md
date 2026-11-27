AppSyncResolver exception handlers

## API contracts
- `AppSyncResolver` method `exception_handler`, parameter `exc_class`: one exception type or a list of types; returns a decorator.
- The decorator stores the function for each type in the instance registry and returns the function unchanged; re-registering a type replaces it.
- Method `_lookup_exception_handler`, parameter `exp_type`: walk `exp_type.__mro__` in order; return the first registered handler, else `None`.
- Handler receives only the exception instance; its return value becomes the entire `resolve` result.
- Batch, `aggregate=True`, or `aggregate=False` with `raise_on_error=True`: matching exception returns the handler value as the whole result, not wrapped in a list.
- Batch, `aggregate=False`, `raise_on_error=False`: per-item errors are caught before `resolve`; handler not called; failed items are `None`; result as today.
- Async batch resolvers follow the sync batch rules. Async single resolvers are not supported: handler not called.

## Workflows
1. `resolve` wraps batch-or-single event parsing and dispatch in one try block; nothing else is wrapped.
2. On exception, look up the handler by the exception's type; if found, return its result immediately, skipping `clear_context`.
3. No handler: re-raise the original exception unchanged.
4. An exception raised inside a handler propagates unchanged.
5. A missing resolver raises `ResolverNotFoundError`, which is not a `ValueError`; it is routed like any exception, so only handlers for it or its base classes match.
6. Normal return path unchanged: clear context unless the response is a coroutine.

## Data model
- `_exception_handlers`: instance dict, type-annotated `dict[type, Callable]`, keyed by exception class, initialized empty in `__init__` after `context`.

## Implementation constraints
- Copy the ApiGatewayResolver registry and MRO-lookup pattern onto `AppSyncResolver`; add no shared base class or parallel mechanism.
- Wrap only the dispatch in `resolve`; leave `_call_single_resolver`, `_call_batch_resolver`, and batch helpers unchanged.
- Keep resolver invocation and argument passing as today; add no helper whose parameters could collide with GraphQL argument names.
- The `isinstance(exc_class, list)` branch in the registration function carries `# pragma: no cover`, as in `ApiGatewayResolver.exception_handler`.
- Numpy-style Parameters and Returns docstrings on both new methods.

## Module architecture
- `aws_lambda_powertools/event_handler/appsync.py`: registry set in `__init__`; `exception_handler` and `_lookup_exception_handler` after `async_batch_resolver`; try block in `resolve`.
- Do not change the `Router` base in `graphql_appsync/router.py`; do not merge handlers in `include_router`.

## Documentation
- `docs/core/event_handler/appsync.md`: `### Exception handling` section after the append_context section, before `### Batch processing`.
- Text: `exception_handler` handles any Python exception, for example validation errors outside the resolver; accepts a list of types.
- Fenced `python` block titled "Exception handling", `hl_lines="5-7 11"`, snippet include of `examples/event_handler_graphql/src/exception_handling_graphql.py`.
- Admonition `???+ warning` with text "This is not supported when using async single resolvers."
- New example `examples/event_handler_graphql/src/exception_handling_graphql.py`, exactly 17 lines:
  - Line 1: import of `AppSyncResolver` only; no other import.
  - Line 2 blank; line 3 creates `app` as an `AppSyncResolver`; lines 4-5 blank.
  - Line 6: `exception_handler` decorator for `ValueError`; line 7 handler `handle_value_error`; line 8 returns a dict with key `message` and value `"error"`.
  - Lines 9-10 blank; line 11: `resolver` decorator with `field_name="createSomething"`; line 12 `create_something()`; line 13 raises `ValueError("Raising an exception")`.
  - Lines 14-15 blank; line 16 `lambda_handler(event, context)`; line 17 returns `app.resolve(event, context)`.
- Two blank lines between top-level definitions.

## Test requirements
- Append to `tests/functional/event_handler/required_dependencies/appsync/test_appsync_single_resolvers.py`, with exactly two blank lines before the new function: `test_exception_handler_with_single_resolver`.
  - Load `appSyncDirectResolver.json`; handler for `ValueError` returns a dict with `message` "error"; `createSomething` raises `ValueError`; assert `result["message"]` equals "error".
- Append to `tests/functional/event_handler/required_dependencies/appsync/test_appsync_batch_resolvers.py`, with exactly two blank lines before each new function:
  - `test_exception_handler_with_batch_resolver_and_raise_exception`: three events with typeName "Query", info.fieldName "listLocations", info.parentTypeName "Post", source ids "1", "2", and [3, 4]; resolver for `listLocations` with raise_on_error true, aggregate false, raising `ValueError`; handler returns the dict with `message` "error"; assert `result["message"]` equals "error".
  - `test_exception_handler_with_batch_resolver_and_no_raise_exception`: same events; raise_on_error false, aggregate false; assert result equals `[None, None, None]`.
- Batch resolver registration: pass `field_name` only, never `type_name`. Dispatch reads the event's `parentTypeName` ("Post"); a `type_name` of "Query" matches nothing and raises `ResolverNotFoundError` before any handler runs.
- Use GIVEN/WHEN/THEN comments and `# noqa AA03 VNE003` on resolver definitions, as sibling tests do.
- Create no new test file; edit or delete no existing test.
