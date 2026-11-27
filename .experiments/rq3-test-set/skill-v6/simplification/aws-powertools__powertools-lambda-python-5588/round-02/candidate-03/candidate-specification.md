AppSyncResolver exception handlers

## API contracts
- `AppSyncResolver.exception_handler` takes `exc_class`: one exception type or a list. It returns a decorator that registers the function for each type in the instance registry, replacing earlier registrations, and returns the function unchanged.
- `_lookup_exception_handler` takes `exp_type`: walk its `__mro__` in order and return the first registered handler, else `None`.
- Handlers receive only the exception instance. Return value becomes the `resolve` result.
- Batch with `aggregate=True`, or `aggregate=False` with `raise_on_error=True`: a matching exception returns the handler value unwrapped.
- Batch with `aggregate=False` and `raise_on_error=False`: per-item errors are caught before `resolve`; handlers are not called; failed items are `None`.
- Async batch resolvers follow the sync batch rules. Async single resolvers are unsupported; handlers are not called.

## Workflows
1. `resolve` wraps batch-or-single parsing and dispatch in one try block.
2. On exception, look up a handler by the exception's type. If found, return its result and skip `clear_context`.
3. No handler: re-raise the original exception unchanged. Exceptions raised inside a handler propagate unchanged.
4. `ResolverNotFoundError` is not a `ValueError`; only handlers for it or its bases match.
5. Normal return path is unchanged: clear context unless the response is a coroutine.

## Data model
- `_exception_handlers`: instance dict typed `dict[type, Callable]`, keyed by exception class, initialized empty in `__init__` after `context`.

## Implementation constraints
- Copy the `ApiGatewayResolver` pattern; add no shared base class or parallel mechanism.
- Wrap only dispatch in `resolve`. Leave `_call_single_resolver`, `_call_batch_resolver`, and batch helpers unchanged.
- Add no helper whose parameters could collide with GraphQL argument names.
- The `isinstance(exc_class, list)` branch carries `# pragma: no cover`, as in `ApiGatewayResolver.exception_handler`.
- Both new methods use numpy-style Parameters and Returns docstrings.

## Module architecture
- `aws_lambda_powertools/event_handler/appsync.py`: registry set in `__init__`; new methods after `async_batch_resolver`; try block in `resolve`.
- Leave `graphql_appsync/router.py` and `include_router` unchanged.

## Documentation
- In `docs/core/event_handler/appsync.md`, add `### Exception handling` between the append_context and `### Batch processing` sections.
- State that `exception_handler` handles any Python exception, not just resolver errors.
- Add a fenced `python` block titled "Exception handling" with `hl_lines="5-7 11"`, including `examples/event_handler_graphql/src/exception_handling_graphql.py`.
- Add a `???+ warning` admonition: "This is not supported when using async single resolvers."
- Create that example with exactly 17 lines: `app` as `AppSyncResolver`; a `ValueError` handler (lines 6-8) returning `message` "error"; a `createSomething` resolver (lines 11-13) raising `ValueError("Raising an exception")`; `lambda_handler` (lines 16-17) returning `app.resolve(event, context)`.

## Test requirements
- Append `test_exception_handler_with_single_resolver` to `tests/functional/event_handler/required_dependencies/appsync/test_appsync_single_resolvers.py`, preceded by two blank lines. Load `appSyncDirectResolver.json`; the `ValueError` handler returns `message` "error" for the exception raised by `createSomething`; assert that message.
- Append to `tests/functional/event_handler/required_dependencies/appsync/test_appsync_batch_resolvers.py`, two blank lines before each function. Both use three events: typeName "Query", fieldName "listLocations", parentTypeName "Post", source ids "1", "2", and [3, 4]. Register a `listLocations` resolver raising `ValueError`, with aggregate false.
  - `test_exception_handler_with_batch_resolver_and_raise_exception`: raise_on_error true; handler returns `message` "error"; assert `result["message"]` equals "error".
  - `test_exception_handler_with_batch_resolver_and_no_raise_exception`: raise_on_error false; assert result equals `[None, None, None]`.
- Register batch resolvers with `field_name` only, never `type_name`: dispatch reads `parentTypeName` "Post", so `type_name` "Query" raises `ResolverNotFoundError` first.
- Use sibling tests' GIVEN/WHEN/THEN comments and `# noqa AA03 VNE003` on resolvers.
- Create no new test file; do not modify existing tests.
