AppSyncResolver exception handlers

## API contracts
- `AppSyncResolver.exception_handler`, parameter `exc_class` (one exception type or a list): returns a decorator that registers the function for each type in the instance registry, replacing earlier registrations, and returns the function unchanged.
- `_lookup_exception_handler`, parameter `exp_type`: walk `exp_type.__mro__` in order; return the first registered handler, else `None`.
- Handlers receive only the exception instance; their return value becomes the whole `resolve` result.
- Batch with `aggregate=True`, or `aggregate=False` with `raise_on_error=True`: a matching exception returns the handler value unwrapped.
- Batch with `aggregate=False` and `raise_on_error=False`: per-item errors are caught before `resolve`; handlers are not called; failed items are `None`.
- Async batch resolvers follow sync batch rules; async single resolvers are unsupported and call no handlers.

## Workflows
1. `resolve` wraps event parsing and dispatch in one try block.
2. On exception, look up the handler by type; if found, return its result, skipping `clear_context`.
3. No handler: re-raise the original exception unchanged. Exceptions raised inside a handler propagate unchanged.
4. A missing resolver raises `ResolverNotFoundError`, which is not a `ValueError`; only handlers for it or its base classes match.
5. Normal return path unchanged: clear context unless the response is a coroutine.

## Data model
- `_exception_handlers`: instance dict typed `dict[type, Callable]`, keyed by exception class, initialized empty in `__init__` after `context`.

## Implementation constraints
- Copy the `ApiGatewayResolver` registry and MRO-lookup pattern; add no shared base class or parallel mechanism.
- Wrap only dispatch in `resolve`; leave `_call_single_resolver`, `_call_batch_resolver`, and batch helpers unchanged.
- Add no helper whose parameters could collide with GraphQL argument names.
- The `isinstance(exc_class, list)` branch carries `# pragma: no cover`, as in `ApiGatewayResolver.exception_handler`.
- Numpy-style docstrings on both new methods.

## Module architecture
- `aws_lambda_powertools/event_handler/appsync.py`: registry set in `__init__`; `exception_handler` and `_lookup_exception_handler` after `async_batch_resolver`; try block in `resolve`.
- Do not change the `Router` base in `graphql_appsync/router.py`; do not merge handlers in `include_router`.

## Documentation
- `docs/core/event_handler/appsync.md`: `### Exception handling` section after the append_context section, before `### Batch processing`, stating that `exception_handler` handles any Python exception, such as validation errors.
- Fenced `python` block titled "Exception handling", `hl_lines="5-7 11"`, including the example file.
- Admonition `???+ warning` reading "This is not supported when using async single resolvers."
- New example `examples/event_handler_graphql/src/exception_handling_graphql.py`, exactly 17 lines: `AppSyncResolver` import, `app`, a `ValueError` handler returning `message` "error", `create_something` with `field_name="createSomething"` raising `ValueError("Raising an exception")`, and `lambda_handler` returning `app.resolve(event, context)`.

## Test requirements
- Append `test_exception_handler_with_single_resolver` to `tests/functional/event_handler/required_dependencies/appsync/test_appsync_single_resolvers.py`, preceded by two blank lines. Load `appSyncDirectResolver.json`; a `ValueError` handler returns `message` "error"; `createSomething` raises `ValueError`; assert `result["message"]` equals "error".
- Append two batch tests to `tests/functional/event_handler/required_dependencies/appsync/test_appsync_batch_resolvers.py`, each preceded by two blank lines. Both use three events (typeName "Query", fieldName "listLocations", parentTypeName "Post", source ids "1", "2", [3, 4]); the resolver raises `ValueError` with `aggregate` false.
  - `test_exception_handler_with_batch_resolver_and_raise_exception`: `raise_on_error` true; assert `result["message"]` equals "error".
  - `test_exception_handler_with_batch_resolver_and_no_raise_exception`: `raise_on_error` false; assert result equals `[None, None, None]`.
- Batch registration passes `field_name` only, never `type_name`: a `type_name` of "Query" misses the "Post" parent and raises `ResolverNotFoundError` before any handler runs.
- Use GIVEN/WHEN/THEN comments and `# noqa AA03 VNE003` on resolver definitions, as sibling tests do.
- Create no new test file; edit no existing test.
