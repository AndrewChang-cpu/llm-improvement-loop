AppSyncResolver exception handlers

## API contracts
- Method `exception_handler`, parameter `exc_class`: one exception type or a list of types; returns a decorator.
- Decorator stores the function per type in the registry, returns it unchanged, and replaces earlier registrations.
- Method `_lookup_exception_handler`, parameter `exp_type`: walk `exp_type.__mro__` in order; return the first registered handler, else `None`.
- The handler receives only the exception; its return value becomes the entire `resolve` result.
- Batch with `aggregate=True`, or `aggregate=False` and `raise_on_error=True`: a matching exception returns the handler value as the whole result, not a list.
- Batch with `aggregate=False` and `raise_on_error=False`: per-item errors are caught before `resolve`, the handler is skipped, and failed items are `None`.
- Async batch resolvers follow the sync batch rules. Async single resolvers are unsupported: the handler is not called.

## Workflows
1. `resolve` wraps batch-or-single event parsing and dispatch in one try block.
2. On exception, find the handler by type; if found, return its result immediately without `clear_context`.
3. With no handler, re-raise the original exception unchanged; exceptions raised inside a handler propagate unchanged.
4. A missing resolver raises `ResolverNotFoundError`, which is not a `ValueError`; only handlers for it or its base classes match.
5. Normal returns are unchanged: clear context unless the response is a coroutine.

## Data model
- `_exception_handlers`: instance dict typed `dict[type, Callable]`, keyed by exception class, initialized empty in `__init__` after `context`.

## Implementation constraints
- Copy the ApiGatewayResolver registry and MRO-lookup pattern; add no shared base class or parallel mechanism.
- Leave `_call_single_resolver`, `_call_batch_resolver`, and batch helpers unchanged.
- Keep invocation and argument passing unchanged; add no helper whose parameters could collide with GraphQL argument names.
- The `isinstance(exc_class, list)` branch carries `# pragma: no cover`, as in `ApiGatewayResolver.exception_handler`.
- Both new methods have numpy-style Parameters and Returns docstrings.

## Module architecture
- `aws_lambda_powertools/event_handler/appsync.py`: registry in `__init__`; `exception_handler` and `_lookup_exception_handler` after `async_batch_resolver`; try block in `resolve`.
- Do not change the `Router` base in `graphql_appsync/router.py` or merge handlers in `include_router`.

## Documentation
- `docs/core/event_handler/appsync.md`: `### Exception handling` section after the append_context section, before `### Batch processing`.
- Text: `exception_handler` handles any Python exception, such as validation errors outside the resolver; accepts a list of types.
- Fenced `python` block titled "Exception handling", `hl_lines="5-7 11"`, including the example file.
- Admonition `???+ warning` with text "This is not supported when using async single resolvers."
- New example `examples/event_handler_graphql/src/exception_handling_graphql.py`, exactly 17 lines: line 1 imports `AppSyncResolver`; line 3 creates `app`; line 6 registers a `ValueError` handler `handle_value_error` (line 7) returning `{"message": "error"}` (line 8); line 11 defines a `resolver` with `field_name="createSomething"`, line 12 `create_something()`, line 13 raising `ValueError("Raising an exception")`; line 16 `lambda_handler(event, context)` returns `app.resolve(event, context)` on line 17; all other lines are blank.

## Test requirements
- Append to `tests/functional/event_handler/required_dependencies/appsync/test_appsync_single_resolvers.py`, with two blank lines before it: `test_exception_handler_with_single_resolver`.
  - Load `appSyncDirectResolver.json`; the `ValueError` handler returns `message` "error"; `createSomething` raises `ValueError`; assert `result["message"]` equals "error".
- Append to `tests/functional/event_handler/required_dependencies/appsync/test_appsync_batch_resolvers.py`, two blank lines before each new function:
  - `test_exception_handler_with_batch_resolver_and_raise_exception`: three events (typeName "Query", fieldName "listLocations", parentTypeName "Post", source ids "1", "2", [3, 4]); `listLocations` resolver with raise_on_error true, aggregate false, raising `ValueError`; handler returns `message` "error"; assert `result["message"]` is "error".
  - `test_exception_handler_with_batch_resolver_and_no_raise_exception`: same events; raise_on_error false, aggregate false; assert result equals `[None, None, None]`.
- Batch registration passes `field_name` only; a `type_name` of "Query" would mismatch the event's parentTypeName "Post" and raise `ResolverNotFoundError`.
- Use GIVEN/WHEN/THEN comments and `# noqa AA03 VNE003` on resolver definitions, as sibling tests do.
- Create no new test file; edit or delete no existing test.
