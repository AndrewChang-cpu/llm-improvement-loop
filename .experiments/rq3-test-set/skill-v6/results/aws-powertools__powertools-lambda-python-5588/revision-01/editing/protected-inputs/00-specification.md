AppSyncResolver exception handlers

## API contracts
- `AppSyncResolver` method `exception_handler`, parameter `exc_class`: one exception type or a list of types.
- `exception_handler` returns a decorator that registers the function for each type and returns it unchanged; re-registering a type replaces it.
- Method `_lookup_exception_handler`, parameter `exp_type`: walk `exp_type.__mro__` in order; return the first registered handler, else `None`.
- Handler receives only the exception instance; its return value becomes the entire `resolve` result.
- Batch, `aggregate=True`: matched exception returns the handler value directly; it is not checked as a list.
- Batch, `aggregate=False`, `raise_on_error=True`: matched exception returns the handler value as the whole result, not a list.
- Batch, `aggregate=False`, `raise_on_error=False`: handler not called; failed items stay `None`; result as today.
- Async batch resolvers: same rules as sync batch. Async single resolvers: not supported; handler not called.

## Workflows
1. `resolve` wraps batch-or-single event parsing and dispatch in one try block; nothing else is wrapped.
2. On exception, look up the handler by the exception's type; if found, return its result immediately, skipping `clear_context`.
3. Exceptions with no handler are re-raised unchanged.
4. An exception raised inside a handler propagates unchanged.
5. Missing-resolver `ValueError`, `ResolverNotFoundError`, and event-parsing errors are routed like any other exception.
6. Normal return path unchanged: clear context unless the response is a coroutine.

## Data model
- `_exception_handlers`: per-instance mapping from exception class to handler function; initialized empty in `__init__` after `context`.

## Implementation constraints
- Duplicate the ApiGatewayResolver registry and MRO-lookup pattern on `AppSyncResolver`; add no shared base class.
- Wrap only inside `resolve`; do not wrap `_call_single_resolver`, `_call_batch_resolver`, or any batch helper.
- Keep the `_call_*` helpers and their graceful and raise-on-error code unchanged.
- Keep resolver invocation and its argument passing as today; add no helper whose parameters can collide with GraphQL argument names such as `func` or `self`.
- Numpy-style Parameters and Returns docstrings, as neighboring methods use.

## Module architecture
- `aws_lambda_powertools/event_handler/appsync.py`: registry in `__init__`; `exception_handler` and `_lookup_exception_handler` after `async_batch_resolver`; try block in `resolve`.
- Do not put the decorator, lookup, or registry on the `Router` base in `graphql_appsync/router.py`, and do not merge handlers in `include_router`.

## Documentation
- `docs/core/event_handler/appsync.md`: `### Exception handling` section after the append_context section, before `### Batch processing`.
- Text: `exception_handler` handles any Python exception, for example validation errors outside the resolver; accepts a list of types.
- Fenced `python` block titled "Exception handling", `hl_lines` value `5-7 11`, snippet include of `examples/event_handler_graphql/src/exception_handling_graphql.py`.
- Admonition `???+ warning` with text "This is not supported when using async single resolvers."
- New example file `examples/event_handler_graphql/src/exception_handling_graphql.py`: AppSyncResolver `app`; ValueError handler returns message "error"; field `createSomething` raises ValueError; `lambda_handler` returns `app.resolve(event, context)`.

## Test requirements
- Append to `tests/functional/event_handler/required_dependencies/appsync/test_appsync_single_resolvers.py`: `test_exception_handler_with_single_resolver`; load `appSyncDirectResolver.json`; resolver raises ValueError; result `message` equals "error".
- Append to `tests/functional/event_handler/required_dependencies/appsync/test_appsync_batch_resolvers.py`:
  - `test_exception_handler_with_batch_resolver_and_raise_exception`: three Query `listLocations` events (parent type `Post`, source ids "1", "2", [3, 4]); `batch_resolver` with raise_on_error true, aggregate false, raising ValueError; result `message` equals "error".
  - `test_exception_handler_with_batch_resolver_and_no_raise_exception`: same events; raise_on_error false, aggregate false; handler not called; result is three `None` values.
- Use GIVEN/WHEN/THEN comments and `# noqa AA03 VNE003` on resolver definitions, as sibling tests do.
- Create no new test file; edit or delete no existing test.
