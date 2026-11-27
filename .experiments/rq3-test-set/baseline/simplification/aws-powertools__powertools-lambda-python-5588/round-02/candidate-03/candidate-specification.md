## Goals
- Let applications register handlers on an AppSyncResolver instance that turn exceptions raised during event dispatch into a response, similar to the HTTP resolver's exception-handler mechanism.
- A matching handler's return value becomes the entire result of the resolve entry point, for single and batch events.

## Scope
In scope:
- Registering handlers for one exception class or a list of classes.
- Routing for single synchronous resolvers; batch resolvers, synchronous or asynchronous, in aggregate mode and in per-item raise-on-error mode; and dispatch-level failures (event decoding, missing single or batch resolver, invalid aggregate batch response).

Out of scope:
- Async single resolvers: exceptions raised when their coroutine is awaited are not routed. Document this as unsupported.
- Graceful per-item failures (raise-on-error disabled): they become empty values and never reach handlers.
- The Router base class: no registration method, handler storage, or handler merging in include_router.
- Exceptions raised by a handler itself; these are not routed again.

## Terminology
- Dispatch: the resolve entry point's work after setting the lambda context references: decoding the event, choosing the single or batch path, and running resolvers.
- Handled exception: a dispatch exception whose concrete class or a base class has a registered handler.
- Aggregate batch: a batch resolver in aggregate mode. It runs once with the whole batch and must return a list when it returns normally.
- Per-item batch: a batch resolver with aggregate off, run once per event. In raise-on-error mode the first failing item ends the batch. In graceful mode each failing item contributes None at its position.

## Workflows
1. Handlers are registered on an AppSyncResolver instance before events are resolved, typically at module import.
2. The entry point sets the lambda context references as today, then runs dispatch inside a guarded region. Dispatch decodes the event: a list is a batch, anything else a single event. Decoded events are stored as today.
3. No exception: existing post-dispatch behavior runs (context is cleared unless the response is a coroutine), and the response is returned.
4. Exception in the guarded region: look up a handler by the exception's concrete class, then its base classes in method-resolution order. If found, call it with the exception and return its result immediately, skipping the post-dispatch context-clear step. If none is found, re-raise the original exception unchanged.
5. Batch outcomes:
   a. Aggregate: call the resolver once with the whole batch and route its exceptions as in step 4. If it returns normally with a non-list, raise the invalid-batch-response error inside the guarded region so it is routable.
   b. Per-item, raise-on-error: process items in order. The first exception stops processing and is routed as in step 4.
   c. Per-item, graceful, synchronous or asynchronous: each item failure is caught inside batch processing and yields an empty value at its position. Handlers are not invoked; the batch returns a list.
   d. Per-item, raise-on-error, asynchronous: all item coroutines run concurrently; the first exception that propagates is routed as in step 4.
   e. No batch resolver found: raise the not-found error inside the guarded region so it is routable.
6. Single synchronous resolver: its exceptions, and a missing single resolver's value error, are routable. Single async resolver: the coroutine returns before it runs, so its exceptions are not routed.

## Data model
- Each AppSyncResolver instance owns a mapping from exception class to handler, starting empty after base initialization.
- Registering a class that already has a handler replaces it. A list registration stores the same handler under each listed class.
- The mapping is per-instance. Router class-level state (current event, current batch event, lambda context) is unchanged.

## API contracts
- Registration: method exception_handler on AppSyncResolver. Input: one exception class or a list. Output: a decorator that registers the decorated callable for those classes and returns that same callable unchanged.
- Handler call: one positional argument, the caught exception instance. Its return value becomes the entry point's entire result, unvalidated and unwrapped in every mode, including batch.
- Lookup: a private method taking an exception type and returning the registered handler or nothing. It checks the type, then its base types in method-resolution order, so the most specific registered class wins.
- Exceptions raised by a handler propagate to the caller of the entry point.
- Batch defaults (unchanged): batch and async batch registration default raise-on-error to off and aggregate to on. A batch resolver runs per-item only when aggregate is explicitly turned off.
- Unchanged: the entry point signature, the resolver, batch resolver, and async batch resolver registration methods, and the Router base's public surface.

## Module architecture
- All production changes are in the AppSyncResolver class in the AppSync module of the event handler package. No new module, dependency, or import; the graphql_appsync package is unchanged.
- Routing happens in one place: the guarded region of the entry point, wrapping both single and batch branches. Only that boundary looks up or calls handlers.
- The single-resolver, sync and async batch, and batch dispatch helpers keep their existing error policy. Graceful per-item handling stays in the batch helpers.
- include_router merges resolvers as today and does not merge handlers.

## Implementation constraints
- Resolver arguments reach the user's resolver unchanged. Do not route resolver invocation through an intermediate helper that forwards the event's argument mapping as keyword arguments alongside its own named parameters; a GraphQL argument named like a helper parameter (for example func or self) must still work.
- Add no name to the resolver invocation path that could collide with user-defined GraphQL argument names.
- The aggregate list check applies only to the resolver's own return value, never to handler output. Batch result shapes are unchanged, and handler output is never inserted into per-item results.
- The registration decorator adds no public names beyond exception_handler.
- The registration method's list branch carries the repository's coverage-exclusion pragma, as in the reference. No test is required for it.

## Naming
- Public: exception_handler. Private: the mapping and lookup method follow the module's leading-underscore convention; the reference names are _exception_handlers and _lookup_exception_handler.
- The registration parameter is named exc_class. Inside the entry point, the caught exception is bound to exp, as in the reference.
- New test functions, test resolvers, and the example file must not shadow Python builtins; do not name a parameter id.
- A test resolver declaring a GraphQL argument named id needs the same suppression comment (rules AA03 and VNE003) as sibling AppSync tests declaring id; otherwise choose another name.

## Error handling
- Unmatched exceptions are re-raised unchanged, with the same type and original traceback. No new exception types.
- Decoding failures and missing-resolver errors are routed if a handler matches; otherwise they are raised as today. Handler exceptions are not routed again.
- Graceful-mode per-item failures keep their existing debug logging and yield empty values without raising.
- Add no new log statements on the exception path. Do not read identifying attributes (such as a name) from handler callables for log messages; partial objects lack them, and an eagerly evaluated message would replace the handled outcome.

## Documentation
- Add a section titled Exception handling to the AppSync event handler documentation, after the Split operations with Router section and before Batch processing.
- Describe the decorator generally: it handles any Python exception and accepts one class or a list. Do not state batch-specific outcomes.
- Include the sample with the documentation's existing include mechanism, from a new example file in the existing GraphQL examples directory; do not inline it. Its resolver takes no parameters.
- Highlight the handler's registration decorator, its definition, and its body through the return statement, plus the resolver's definition line. Do not highlight the resolver's decorator line.
- Add a warning admonition that exception handling is not supported for async single resolvers.
- Comments describe only the annotated code's behavior in terms of this module. Do not cite another resolver (including the HTTP resolver) or the reference as precedent. A comment explaining why the handled path skips context clearing must describe AppSync's own dispatch behavior.
- The lookup method's docstring uses the same parameters and returns layout as the registration method's docstring.

## Compatibility
- Minimum Python is 3.8, and CI runs tests on 3.8. Every new line of code and test must run on 3.8. Production annotations may use built-in generic forms, since the module already defers annotation evaluation.
- Test modules lack a deferred-annotation import. Annotations in new test helpers and resolvers must not subscript built-in generics (for example list, dict, type); use the typing generics the module already imports, or omit the annotation.
- With no handlers registered, every event shape behaves as today. The Router base's public behavior and existing decorators are unchanged.

## Behavioral acceptance criteria
1. A single synchronous resolver raising a registered exception returns the handler's result.
2. A single event naming a field with no resolver raises a value error; with a handler for that class, the handler's result is returned.
3. Per-item, raise-on-error (aggregate off, raise-on-error on): a three-item batch where every item raises, with a handler for that class, returns the handler's value as the entire result, not a list.
4. Per-item, graceful (aggregate off, raise-on-error off), same handler: a list of three empty values; the handler is not invoked.
5. Aggregate (default) synchronous batch whose resolver raises: a dict-returning handler's value is the result, with no invalid-batch-response error.
6. Aggregate batch resolver returning a non-list with no exception: the invalid-batch-response error is raised when no handler matches it.
7. Per-item, raise-on-error, asynchronous: the handler's value is the entire result.
8. Per-item, graceful, asynchronous: each failing item yields an empty value; no handler is invoked.
9. Subclass routing: (a) a subclass without its own handler uses its nearest base class's handler; (b) when both have handlers, the subclass's handler is used.
10. An exception with no matching handler propagates unchanged.
11. A handler that raises causes that exception to propagate.
12. An exception from a single async resolver is not routed.
13. Registering a list of classes routes each listed class to the same handler.
14. The decorated name still refers to the original callable.
15. A batch resolver that cannot be found raises the not-found error when no handler matches; when one matches, the handler's result is the response.

## Test requirements
- Add batch cases to the batch module and single cases to the single module in tests/functional/event_handler/required_dependencies/appsync/; create no new module. Use the same GIVEN / WHEN / THEN markers as those modules.
- Cover at least criteria 1, 3, 4, 5, 6, 7, 9, and 10, with each of criterion 9's two cases in a separate test.
- Every per-item batch test explicitly turns aggregate off in its registration. Aggregate tests rely on the default and must not turn it off; a batch test that does not turn aggregate off is an aggregate test and must be set up and named as one.
- Test names and comments must match setup. A test named for no handler must not register a handler for the raised exception; a subclass-fallback test must not register a handler on the subclass.
- Assert exact values: the handler's return value, and the three-empty-value list in graceful mode. Existing batch and single tests must still pass.
- Before finishing, check new test parameter names against the builtin-shadowing rule, and check new test annotations against the Compatibility rule.
