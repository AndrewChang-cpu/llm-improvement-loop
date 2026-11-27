AppSyncResolver exception handlers

## API contracts
- `AppSyncResolver.exception_handler`, parameter `exc_class`: one exception type or a list; returns a decorator.
- The decorator registers the function for each type in the instance registry, replacing earlier registrations, and returns the function unchanged.
- `_lookup_exception_handler`, parameter `exp_type`: walk `exp_type.__mro__` in order; return the first registered handler, else `None`.
- Handlers receive only the exception; their return value becomes the entire `resolve` result.
- Batch with `aggregate=True`, or `aggregate=False` with `raise_on_error=True`: a matching exception returns the handler value unwrapped.
- Batch with `aggregate=False` and `raise_on_error=False`: per-item errors are caught before `resolve`; handlers are not called; failed items are `None`.
- Async batch resolvers follow the sync batch rules. Async single resolvers are unsupported: handlers are not called.

## Workflows
1. `resolve` wraps batch-or-single parsing and dispatch in one try block; nothing else is wrapped.
2. On exception, find the handler by the exception's type; if found, return its result and skip `clear_context`.
3. No handler: re-raise the original exception. Exceptions raised inside a handler propagate unchanged.
4. A missing resolver raises `ResolverNotFoundError`, which is not a `ValueError`; only handlers for it or its base classes match.
5. Normal return path is unchanged.

## Data model
- `_exception_handlers`: instance dict typed `dict[type, Callable]`, initialized empty in `__init__` after `context`.

## Implementation constraints
- Copy the `ApiGatewayResolver` registry and MRO-lookup pattern; add no shared base class or parallel mechanism.
- Leave `_call_single_resolver`, `_call_batch_resolver`, and batch helpers unchanged; add no helper whose parameters could collide with GraphQL argument names.
- Mark the `isinstance(exc_class, list)` branch `# pragma: no cover`, as `ApiGatewayResolver.exception_handler` does.
- Use numpy-style Parameters and Returns docstrings on both new methods.

## Module architecture
- `aws_lambda_powertools/event_handler/appsync.py`: registry set in `__init__`; new methods after `async_batch_resolver`; try block in `resolve`.
- Do not change the `Router` base or merge handlers in `include_router`.

## Documentation
- `docs/core/event_handler/appsync.md`: add `### Exception handling` after the append_context section, before `### Batch processing`.
- State that `exception_handler` handles any Python exception, such as validation errors outside the resolver.
- Add a fenced `python` block titled "Exception handling" with `hl_lines="5-7 11"`, snippet-including the example below.
- Add a `???+ warning` admonition: "This is not supported when using async single resolvers."
- New example `examples/event_handler_graphql/src/exception_handling_graphql.py`, exactly 17 lines:
  - Line 1 imports `AppSyncResolver`; line 3 creates `app`.
  - Lines 6-8: `exception_handler` for `ValueError`, handler `handle_value_error` returning `{"message": "error"}`.
  - Lines 11-13: `resolver` with `field_name="createSomething"`; `create_something()` raises `ValueError("Raising an exception")`.
  - Lines 16-17: `lambda_handler(event, context)` returns `app.resolve(event, context)`.

## Test requirements
- Append `test_exception_handler_with_single_resolver` to `tests/functional/event_handler/required_dependencies/appsync/test_appsync_single_resolvers.py`: load `appSyncDirectResolver.json`, make `createSomething` raise `ValueError`, assert `result["message"]` equals "error".
- Append to `tests/functional/event_handler/required_dependencies/appsync/test_appsync_batch_resolvers.py`, two blank lines before each:
  - `test_exception_handler_with_batch_resolver_and_raise_exception`: three events with typeName "Query", info.fieldName "listLocations", info.parentTypeName "Post", source ids "1", "2", [3, 4]; resolver raises `ValueError` with raise_on_error true, aggregate false; assert `result["message"]` equals "error".
  - `test_exception_handler_with_batch_resolver_and_no_raise_exception`: same events, raise_on_error false, aggregate false; assert result equals `[None, None, None]`.
- Register batch resolvers with `field_name` only, never `type_name`: dispatch reads `parentTypeName` ("Post"), and `type_name` "Query" raises `ResolverNotFoundError` before any handler runs.
- Use GIVEN/WHEN/THEN comments and `# noqa AA03 VNE003` on resolver definitions.
- Create no new test file; do not modify existing test functions.
