## Goals
- Let applications register handlers on an AppSyncResolver instance that turn exceptions raised during event dispatch into a response, similar to the HTTP resolver's exception handlers.
- When a handler matches, its return value becomes the entire result of the resolve entry point, for single and batch events.
- Unmatched exceptions keep their current behavior.

## Scope
In scope:
- Registering handlers for one exception class or a list of classes.
- Routing for single synchronous resolvers; batch resolvers, synchronous or asynchronous, in aggregate mode and in per-item mode with raise-on-error; and dispatch-level failures (event decoding, missing single resolver, missing batch resolver, invalid aggregate batch response).

Out of scope:
- Async single resolvers. Exceptions raised when their coroutine is awaited are not routed; document this as unsupported.
- Graceful per-item failures (raise-on-error disabled). They become empty values and never reach handlers.
- The shared Router base class: no registration method, handler storage, or handler merging.
- Exceptions raised by a handler itself; they are not routed again.

## Terminology
- Dispatch: what the resolve entry point does after setting the lambda context references: decoding the event, choosing the single or batch path, and running resolvers.
- Handled exception: a dispatch exception whose concrete class or a base class has a registered handler.
- Aggregate batch: a batch resolver in aggregate mode, invoked once with the whole batch.
- Per-item batch: a batch resolver with aggregate off, invoked once per event. With raise-on-error on, the first failing item ends the batch. With raise-on-error off (graceful mode), each failing item contributes None at its position.
- Whole-response replacement: the handler's return value becomes the entry point's result instead of the resolver's output.

## Workflows
1. Handlers are registered on an AppSyncResolver instance before events are resolved, typically at module import.
2. The entry point sets the lambda context references as today, then runs dispatch inside a guarded region.
3. Dispatch decodes the event. A list is a batch; anything else is a single event. Decoded events are stored as current event state as today, and the matching path runs.
4. No exception: existing post-dispatch behavior runs (context is cleared unless the response is a coroutine), and the response is returned.
5. Exception in the guarded region: look up a handler by the exception's concrete class, then its base classes in method-resolution order. If found, return its result immediately as whole-response replacement, skipping post-dispatch context clearing. If none is found, re-raise the original exception unchanged.
6. Batch outcomes:
   a. Aggregate: the resolver is called once with the whole batch; its exceptions are routed as in step 5. If it returns normally with a non-list, the invalid-batch-response error is raised inside the guarded region and is routable. Handler output is never checked against the list type.
   b. Per-item, raise-on-error: items are processed in order; the first exception stops processing and is routed as in step 5.
   c. Per-item, graceful, synchronous or asynchronous: each item failure yields an empty value at its position, caught inside batch processing. Handlers are not invoked; the batch returns a list.
   d. Per-item, raise-on-error, asynchronous: all item coroutines run concurrently; the first exception that propagates is routed as in step 5.
   e. No batch resolver found: the not-found error is raised inside the guarded region and is routable.
7. Single synchronous resolver: its exceptions, and a missing single resolver's value error, are routable.
8. Single async resolver: the coroutine is returned before it runs, so its exceptions are not routed.

## Data model
- Each AppSyncResolver instance owns a mapping from exception class to handler, starting empty.
- Registering a class that already has a handler replaces it. A list registration stores the same handler under each class.
- The mapping is per-instance. Router class-level state (current event, current batch event, lambda context) is unchanged.

## API contracts
- Registration: method exception_handler on AppSyncResolver. Input: one exception class or a list of them. Output: a decorator that registers the decorated callable for those classes and returns that same callable unchanged.
- Handler call: invoked with exactly one positional argument, the caught exception instance. Its return value becomes the entry point's entire result, unvalidated and unwrapped in every mode, including batch.
- Lookup: a private method taking an exception type and returning the registered handler or nothing. It checks the type, then its base types in method-resolution order, so the most specific registered class wins.
- Batch defaults, which per-item behavior depends on: batch and async batch registration default raise-on-error to off and aggregate to on. A batch resolver runs per-item only when aggregate is explicitly turned off.
- Unchanged: the entry point signature, the resolver, batch resolver, and async batch resolver registration methods, and the Router base's public surface.

## Module architecture
- All production changes are in the AppSyncResolver class in the AppSync module of the event handler package. No new module; the graphql_appsync package is unchanged.
- Routing happens in one place: the guarded region of the entry point, wrapping both single and batch branches. Only that boundary looks up or calls handlers.
- The single-resolver, sync and async batch, and batch dispatch helpers keep their existing error policy and do not route or look up handlers. Graceful per-item handling stays in the batch helpers.
- include_router merges resolvers as today and does not merge handlers.

## Implementation constraints
- Resolver arguments reach the user's resolver unchanged. Do not route resolver invocation through an intermediate helper that passes the event's arguments as keyword arguments alongside its own named parameters; a GraphQL argument named like a helper parameter (for example func or self) must still work.
- Add no name to the resolver invocation path that could collide with user-defined GraphQL argument names.
- The aggregate list check applies only to the resolver's own return value, never to handler output.
- Batch result shapes are unchanged. Handler output is never inserted into per-item results.
- The registration decorator adds no public names beyond exception_handler.

## Dependencies
- No new third-party or internal dependencies and no new imports.

## Naming
- Public: exception_handler. Private: the mapping and lookup method use a leading underscore; the reference names are _exception_handlers and _lookup_exception_handler.
- The registration parameter is named exc_class. In the entry point, the caught exception is bound to exp, as in the reference.
- New test functions, test resolvers, and example files must not shadow Python builtins; do not name a parameter id.
- A test resolver declaring a GraphQL field argument named id carries the same suppression comment (rules AA03 and VNE003) as sibling AppSync test functions declaring id in that module. Otherwise choose another name.

## Error handling
- Unmatched exceptions are re-raised unchanged, with the same type and original traceback. No new exception types.
- Decoding failures and missing-resolver errors are routed if a handler matches, otherwise raised as today.
- Graceful-mode per-item failures keep their existing debug logging, yield empty values, and do not raise.

## Logging
- Add no new log statements on the exception path.
- Do not read identifying attributes such as a name from handler callables for log messages. Some callables, such as partial objects, lack them, and an eagerly evaluated message would raise and replace the handled outcome.

## Documentation
- Add a section titled Exception handling to the AppSync event handler documentation, after Split operations with Router and before Batch processing.
- Describe the decorator generally: it handles any Python exception and accepts one class or a list. Do not state batch-specific outcomes.
- Include the sample with the documentation's existing include mechanism, from a new example file in the existing GraphQL examples directory; do not inline it. The sample's resolver takes no parameters, so it needs no lint suppression.
- Highlight the handler's registration decorator, its definition, and its body through the return statement, plus the resolver's definition line. Do not highlight the resolver's decorator line.
- Add a warning admonition that exception handling is not supported for async single resolvers.
- Comments describe only the annotated code's behavior in this module. Do not cite another resolver, including the HTTP resolver, or the reference as precedent. A comment explaining why the handled path skips context clearing must describe AppSync's own dispatch behavior.
- The lookup method's docstring uses the same parameters and returns layout as the registration method's docstring.

## Maintainability
- The list branch of the registration method carries the repository's coverage-exclusion pragma, as in the reference. No test is required for it.

## Compatibility
- Minimum Python is 3.8, and CI runs tests on 3.8. Every new line of code and test must run on 3.8.
- Production annotations may use built-in generic forms, since the module already defers annotation evaluation.
- Test modules lack a deferred-annotation import. Annotations in new test helpers and resolvers must not subscript built-in generics (for example list, dict, type); use the typing generics the module already imports, or omit the annotation.
- With no handlers registered, every event shape behaves as today.

## Behavioral acceptance criteria
1. A single synchronous resolver raising a registered exception returns the handler's result.
2. A single event naming a field with no resolver raises a value error; with a handler for that class, the handler's result is returned.
3. Per-item, raise-on-error (aggregate off): a three-item batch where every item raises returns the handler's value as the entire result, not a list.
4. Per-item, graceful (aggregate off, raise-on-error off), same handler: the result is a list of three empty values and the handler is not invoked.
5. Aggregate (default) synchronous batch whose resolver raises: a dict-returning handler's value is the result, with no invalid-batch-response error.
6. Aggregate batch resolver returning a non-list with no exception: the invalid-batch-response error is raised when no handler matches it.
7. Per-item, raise-on-error, asynchronous: the handler's value is the entire result.
8. Per-item, graceful, asynchronous: each failing item yields an empty value; no handler is invoked.
9. Subclass routing: (a) a subclass without its own handler is handled by its nearest base class's handler; (b) when both have handlers, the subclass's handler is used.
10. An exception with no matching handler propagates unchanged; a handler that raises propagates its exception.
11. An exception from a single async resolver is not routed.
12. Registering a list of classes routes each listed class to the same handler; the decorated name still refers to the original callable.
13. A batch resolver that cannot be found raises the not-found error when no handler matches; when one matches, the handler's result is the response.

## Test requirements
- Add tests to the existing AppSync test modules under tests/functional/event_handler/required_dependencies/appsync/: batch cases in the batch module, single cases in the single module. Create no new module. Use the same GIVEN / WHEN / THEN comment markers.
- Cover at least criteria 1, 3, 4, 5, 6, 7, 9, and 10, with criterion 9's two cases in separate tests.
- Every per-item batch test explicitly turns aggregate off. Aggregate tests rely on the default and must not turn it off; a batch test that does not turn aggregate off is an aggregate test and must be named and set up as one.
- Test names and comments must match setup. A test named for no handler must not register a handler for the raised exception; a subclass-fallback test must not register a handler on the subclass.
- Assert exact values: the handler's return value, and the three-empty-value list in graceful mode.
- Existing batch and single tests must still pass. Check new parameter names against the builtin-shadowing rule and new annotations against the Compatibility rule.
