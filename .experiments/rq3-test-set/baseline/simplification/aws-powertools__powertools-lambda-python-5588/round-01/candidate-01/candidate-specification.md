## Goals
- Let applications register handlers on an AppSyncResolver instance that turn exceptions raised during dispatch of an AppSync event into a response, following the exception-handler mechanism of the HTTP resolver.
- When a handler matches, its return value becomes the entire result of the resolve entry point, for single and batch events alike.
- Unmatched exceptions keep their current behavior.

## Scope
In scope:
- Registering handlers for one exception class or a list of classes.
- Routing for single synchronous resolvers; batch resolvers, synchronous or asynchronous, in aggregate mode and in per-item mode with raise-on-error enabled; and dispatch-level failures (event decoding, missing single resolver, missing batch resolver, invalid aggregate batch response).

Out of scope:
- Async single resolvers: exceptions surfacing when their coroutine is awaited are not routed. Document this as unsupported.
- Per-item failures in graceful mode (raise-on-error disabled): absorbed inside batch processing as empty values, so they never reach handlers.
- The shared Router base class: no registration method, handler storage, or handler merging in include_router.
- Exceptions raised by a handler itself: not routed again.

## Terminology
- Dispatch: everything the resolve entry point does after setting the lambda context references: decoding the event, choosing the single or batch path, and running resolvers.
- Handled exception: an exception raised during dispatch whose concrete class or a base class has a registered handler.
- Aggregate batch: a batch resolver registered in aggregate mode. It is invoked once with the whole batch and must return a list when it returns normally.
- Per-item batch: a batch resolver registered with aggregate turned off. It is invoked once per event.
- Raise-on-error mode: a per-item batch resolver with raise-on-error enabled. The first failing item ends the batch.
- Graceful mode: a per-item batch resolver with raise-on-error disabled. Each failing item contributes an empty value (None) at its position.
- Whole-response replacement: the handler's return value becomes the entry point's result, in place of the value or list the resolver would have produced.

## Workflows
1. Handlers are registered on an AppSyncResolver instance before events are resolved, typically at module import.
2. The entry point sets the lambda context references as today, then runs dispatch inside a guarded region.
3. Dispatch decodes the event. A list is a batch; anything else is a single event. The decoded event or events are stored as current event state as today, and the matching path runs.
4. No exception: the existing post-dispatch behavior runs (the context is cleared unless the response is a coroutine), and the response is returned.
5. Exception inside the guarded region: look up a handler by the exception's concrete class, then by its base classes in method-resolution order. If one is found, call it with the exception instance and return its result immediately, skipping the post-dispatch context clear as the reference does. If none is found, re-raise the original exception unchanged.
6. Batch outcomes:
   a. Aggregate: the resolver is called once with the whole batch. Its exceptions are routed as in step 5. If it returns normally with a non-list value, the invalid-batch-response error is raised inside the guarded region and is routable. Handler output is never checked against the list type.
   b. Per-item, raise-on-error: items are processed in order. The first exception stops processing and is routed as in step 5.
   c. Per-item, graceful, synchronous and asynchronous: each item failure is caught inside batch processing and yields an empty value at that position. Handlers are not invoked, and the batch returns a list.
   d. Per-item, raise-on-error, asynchronous: all item coroutines run concurrently; the first propagated exception is routed as in step 5.
   e. No batch resolver found: the not-found error is raised inside the guarded region and is routable.
7. Single synchronous resolver: a resolver exception, or a missing single resolver (a value error raised inside the guarded region), is routable.
8. Single async resolver: the coroutine is returned before it runs, so its exceptions are not routed.

## Data model
- Each AppSyncResolver instance owns a mapping from exception class to handler callable. It starts empty after base initialization.
- Registering a class that already has a handler replaces that handler. A list registration stores the same handler under each listed class.
- The mapping is per-instance. Router class-level state (current event, current batch event, lambda context) is unchanged.

## API contracts
- Registration: a method named exception_handler on AppSyncResolver. Input: one exception class or a list of classes. Output: a decorator that registers the decorated callable for those classes and returns that same callable unchanged.
- Handler call: the handler receives exactly one positional argument, the caught exception instance. Its return value becomes the entire result of the entry point, unvalidated and unwrapped in every mode, including batch. Exceptions the handler raises propagate to the caller.
- Lookup: a private method on AppSyncResolver that takes an exception type and returns the registered handler or nothing. It checks the type first, then its base types in method-resolution order, so the most specific registered class wins.
- Existing batch defaults (unchanged, but per-item behavior depends on them): batch and async batch registration default raise-on-error to off and aggregate to on. A batch resolver runs per-item only when aggregate is explicitly turned off.
- Unchanged: the entry point signature, the resolver, batch resolver, and async batch resolver registration methods, and the Router base's public surface. Exception registration is not exposed on Router.

## Module architecture
- All production changes are confined to the AppSyncResolver class in the AppSync module of the event handler package. No new module is created, and the graphql_appsync package is unchanged.
- Routing happens in exactly one place: the guarded region of the entry point, which wraps both the single and batch branches. Only that boundary looks up or calls handlers.
- The single-resolver helper and the synchronous, asynchronous, and dispatch batch helpers keep their existing error policy. Graceful per-item handling stays in the batch helpers.
- include_router merges resolvers as today and does not merge handlers.

## Implementation constraints
- Resolver arguments must reach the user's resolver unchanged. Do not route resolver invocation through an intermediate helper that passes the event's argument mapping as keyword pass-through alongside its own named parameters, because a GraphQL argument named like a helper parameter (for example func or self) must still work.
- Do not add any name to the resolver invocation path that could collide with user-defined GraphQL argument names.
- The aggregate list check applies only to the resolver's own return value. It must not be applied to, or reject, handler output.
- Batch result shapes are unchanged. Handler output is never inserted into per-item results.
- The registration decorator adds no public names beyond exception_handler.

## Dependencies
- No new third-party or internal dependencies and no new imports. The reference uses only the module's existing imports.

## Naming
- Public: exception_handler. Private: the mapping and the lookup method use the module's leading-underscore convention, as the reference's _exception_handlers and _lookup_exception_handler do.
- The registration parameter is named exc_class. Inside the entry point, the caught exception is bound to exp.
- Identifiers in new test functions, test resolvers, and the example file must not shadow Python builtins; do not name a parameter id. The lint configuration enables builtin-shadowing rules, and its per-directory exemptions for tests and examples do not cover them.
- If a test resolver needs a GraphQL field argument named id, its function carries the same lint-suppression comment (rules AA03 and VNE003) as sibling AppSync test functions declaring id in the same module. Otherwise, choose another parameter name.

## Error handling
- Unmatched exceptions are re-raised unchanged, with the same type and original traceback. No new exception types are introduced.
- Decoding failures and missing-resolver errors follow the same rule: routed if a handler matches, otherwise raised as today.
- Exceptions raised by a handler are not routed again.
- Graceful-mode per-item failures keep their existing debug logging and yield empty values; they do not raise.

## Logging
- Add no new log statements on the exception path, as the reference does.
- Do not read identifying attributes such as a name from handler callables for log messages. Some callables, such as partial objects, lack them, and an attribute read in an eagerly evaluated log message raises an error that replaces the handled outcome.

## Documentation
- Add a section titled Exception handling to the AppSync event handler documentation, after Split operations with Router and before Batch processing.
- Describe the decorator generally: it handles any Python exception and accepts one class or a list. Do not state batch-specific outcomes.
- Include the sample with the documentation's existing include mechanism, from a new example file in the existing GraphQL examples directory. Do not inline it.
- The sample's resolver takes no parameters, so it needs no argument names and no lint suppression.
- Highlight the handler's registration decorator, its definition, and its body through the return statement, plus the resolver's definition line. Do not highlight the resolver's decorator line.
- Add a warning admonition stating that exception handling is not supported for async single resolvers.
- Code comments describe only the annotated code's behavior in terms of this module. Do not cite another resolver, including the HTTP resolver, or the reference as precedent. The HTTP resolver clears context after every invocation, including handled exceptions, so no comment may say it skips clearing. A comment explaining why the handled path skips context clearing must describe AppSync's own dispatch behavior.
- The lookup method's docstring uses the same parameters and returns sections as the registration method's docstring.

## Reliability
- A handled exception returns before the post-dispatch context-clear step. Unhandled exceptions leave context handling as it is today.
- Graceful-mode items are isolated: one failing item does not change other items' results.
- In raise-on-error mode, processing stops at the first failing item, and the handler's value replaces the whole response.

## Maintainability
- The list branch of the registration method carries the repository's coverage-exclusion pragma comment, as the reference does. No test is required for it.

## Compatibility
- The minimum Python version is 3.8, and CI runs tests on 3.8. Every new line of code and test must import and run on 3.8.
- Production annotations rely on the module's existing deferred-annotation import and may use the built-in generic forms already used there.
- Test modules lack a deferred-annotation import. Annotations in new test helpers and resolvers must not subscript built-in generics (for example list, dict, or type); use the typing generics the module already imports, or omit the annotation.
- With no handlers registered, every event shape behaves as today, including graceful and raise-on-error batch resolvers.
- Router base public behavior, existing decorators, and async single resolvers are unchanged.

## Behavioral acceptance criteria
1. A single synchronous resolver that raises a registered exception returns the handler's result.
2. A single event naming a field with no resolver raises a value error; with a handler registered for that class, the handler's result is returned.
3. Per-item, raise-on-error (aggregate off): a three-item batch where every item raises, with a handler for the raised class, returns the handler's value as the entire result, not a list.
4. Per-item, graceful (aggregate off, raise-on-error off), same handler registered: the result is a list of three empty values, and the handler is not invoked.
5. Aggregate (default) synchronous batch whose resolver raises: a dict-returning handler's value is the result, with no invalid-batch-response error.
6. Aggregate (default) batch resolver returning a non-list with no exception, and no matching handler: the invalid-batch-response error is raised.
7. Per-item, raise-on-error, asynchronous (aggregate off): the handler's value is the entire result.
8. Per-item, graceful, asynchronous (aggregate off): each failing item yields an empty value, and no handler is invoked.
9. Subclass routing follows method-resolution order. (a) A subclass without its own handler, whose base class has one, is handled by the base handler. (b) When both have handlers, the subclass's handler is used.
10. An exception with no matching handler propagates unchanged.
11. A handler that itself raises causes that exception to propagate.
12. An exception from a single async resolver is not routed to a handler.
13. Registering a list of classes routes each listed class to the same handler.
14. The decorated name still refers to the original callable.
15. A batch resolver that cannot be found raises the not-found error when no handler matches; when a handler matches, its result is the response.

## Test requirements
- Add new tests to the existing AppSync test modules under tests/functional/event_handler/required_dependencies/appsync/: batch cases in the batch module, single cases in the single module. Do not create a new test module.
- Each new test uses the same GIVEN / WHEN / THEN comment markers as those modules.
- Cover at least criteria 1, 3, 4, 5, 6, 7, 9, and 10, with separate tests for both cases of criterion 9 (subclass fallback to a base handler; subclass handler overriding a base handler).
- Every per-item batch test explicitly turns aggregate off in its registration. Aggregate tests rely on the default and must not turn it off; a batch test that does not turn aggregate off is an aggregate test and must be set up and named as one.
- Test names and comments match what the test sets up. A test named for no handler applying must not register a handler for the exception it raises. A subclass-fallback test must not register a handler on the subclass.
- Assert exact values: the handler's return value, and the three-empty-value list for graceful mode.
- Existing batch and single tests must continue to pass.
- Before finishing, check each new test function's parameter names against the builtin-shadowing rule; any new parameter named id carries the sibling suppression comment or is renamed. Check every annotation in new test helpers and resolvers against the test-module rule and replace built-in generic subscripts with the module's typing generics or remove them.
