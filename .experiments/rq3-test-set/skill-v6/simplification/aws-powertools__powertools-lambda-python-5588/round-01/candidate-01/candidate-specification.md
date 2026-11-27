AppSyncResolver exception handlers

## API contracts
- `AppSyncResolver` method `exception_handler`, parameter `exc_class`: one exception type or a list of types; returns a decorator that stores the function for each type in the instance registry and returns the function unchanged. Re-registering a type replaces it.
- Method `_lookup_exception_handler`, parameter `exp_type`: walk `exp_type.__mro__` in order; return the first registered handler, else `None`.
- Handlers receive only the exception instance. Their return value becomes the entire `resolve` result.
- Batch resolvers, `aggregate=True`, or `aggregate=False` with `raise_on_error=True`: a matching exception returns the handler value as the whole result, not wrapped in a list.
- Batch with `aggregate=False` and `raise_on_error=False`: per-item errors are caught before `resolve`; handlers are not called; failed items are `None`; otherwise unchanged.
- Async batch resolvers follow the sync batch rules. Async single resolvers are unsupported: handlers are not called.

## Workflows
1. `resolve` wraps only batch-or-single event parsing and dispatch in one try block.
2. On exception, look up the handler by the exception's type. If found, return its result immediately, skipping `clear_context`.
3. No handler: re-raise the original exception unchanged. An exception raised inside a handler propagates unchanged.
4. A missing resolver raises `ResolverNotFoundError`, which is not a `ValueError`. It is routed like any exception, so only handlers for it or its base classes match.
5. Normal return path is unchanged: clear context unless the response is a coroutine.

## Data model
- `_exception_handlers`: instance dict annotated `dict[type, Callable]`, keyed by exception class, initialized empty in `__init__` after `context`.

## Implementation constraints
- Copy the `ApiGatewayResolver` registry and MRO-lookup pattern; add no shared base class or parallel mechanism.
- Wrap only dispatch in `resolve`. Leave `_call_single_resolver`, `_call_batch_resolver`, and batch helpers unchanged.
- Keep resolver invocation and argument passing as today. Add no helper whose parameters could collide with GraphQL argument names.
- Mark the `isinstance(exc_class, list)` branch `# pragma: no cover`, as `ApiGatewayResolver.exception_handler` does.
- Both new methods get numpy-style Parameters and Returns docstrings.

## Module architecture
- `aws_lambda_powertools/event_handler/appsync.py`: registry set in `__init__`; `exception_handler` and `_lookup_exception_handler` after `async_batch_resolver`; try block in `resolve`.
- Do not change the `Router` base in `graphql_appsync/router.py` or merge handlers in `include_router`.

## Documentation
- `docs/core/event_handler/appsync.md`: add `### Exception handling` after the append_context section and before `### Batch processing`.
- Text: `exception_handler` handles any Python exception, such as validation errors outside the resolver, and accepts a list of types.
- Add a fenced `python` block titled "Exception handling" with `hl_lines="5-7 11"`, using a snippet include of `examples/event_handler_graphql/src/exception_handling_graphql.py`.
- Add a `???+ warning` admonition: "This is not supported when using async single resolvers."
- Create that example with exactly 17 lines: line 1 imports only `AppSyncResolver`; line 3 creates `app`; lines 6-8 register a `ValueError` handler `handle_value_error` returning a dict with `message` "error"; lines 11-13 define a resolver with `field_name="createSomething"` whose function `create_something()` raises `ValueError("Raising an exception")`; lines 16-17 define `lambda_handler` returning `app.resolve(event, context)`. Use two blank lines between top-level definitions.

## Test requirements
- Append `test_exception_handler_with_single_resolver` to `tests/functional/event_handler/required_dependencies/appsync/test_appsync_single_resolvers.py`, with two blank lines before it. Load `appSyncDirectResolver.json`; a `ValueError` handler returns `message` "error"; `createSomething` raises `ValueError`; assert `result["message"]` equals "error".
- Append to `tests/functional/event_handler/required_dependencies/appsync/test_appsync_batch_resolvers.py`, with two blank lines before each:
  - `test_exception_handler_with_batch_resolver_and_raise_exception`: three events with typeName "Query", info.fieldName "listLocations", info.parentTypeName "Post", source ids "1", "2", and [3, 4]; resolver with raise_on_error true, aggregate false, raising `ValueError`; assert `result["message"]` equals "error".
  - `test_exception_handler_with_batch_resolver_and_no_raise_exception`: same events, raise_on_error false, aggregate false; assert result equals `[None, None, None]`.
- Register batch resolvers with `field_name` only, never `type_name`. Dispatch reads the event's `parentTypeName` ("Post"); `type_name="Query"` matches nothing and raises `ResolverNotFoundError` before any handler runs.
- Use GIVEN/WHEN/THEN comments and `# noqa AA03 VNE003` on resolver definitions, as sibling tests do.
- Create no new test file; edit or delete no existing test.
