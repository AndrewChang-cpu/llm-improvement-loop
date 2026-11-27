## Goals
- Let applications register handlers on an AppSyncResolver instance that turn exceptions raised while the resolver dispatches an AppSync event into a response. The mechanism follows the same idea as the exception-handler mechanism for HTTP resolvers.
- When a handler matches, its return value becomes the entire result of the resolve entry point, for single and batch events alike.
- Exceptions that no handler matches keep their current behavior.

## Scope
In scope:
- Registering handlers on AppSyncResolver for one exception class or for a list of exception classes.
- Routing for: single synchronous resolvers; batch resolvers that are synchronous or asynchronous, in aggregate mode and in per-item mode with raise-on-error enabled; and dispatch-level failures (event decoding, a missing single resolver, a missing batch resolver, and an invalid aggregate batch response).

Out of scope:
- Async single resolvers. Exceptions that surface when their coroutine is awaited are not routed. This must be documented as unsupported.
- Per-item failures in graceful mode (raise-on-error disabled). These are absorbed inside batch processing as empty values and never reach handlers.
- The shared Router base class. It gets no registration method, no handler storage, and no handler merging in include_router.
- Exceptions raised by a handler itself. They are not routed to handlers again.

## Terminology
- Dispatch: everything the resolve entry point does after it sets the lambda context references: decoding the event, choosing the single or batch path, and running resolvers.
- Handled exception: an exception raised during dispatch whose concrete class, or one of its base classes, has a registered handler.
- Aggregate batch: a batch resolver registered in aggregate mode. It is invoked once with the whole batch and must return a list when it returns normally.
- Per-item batch: a batch resolver registered with aggregate mode turned off. It is invoked once per event in the batch.
- Raise-on-error mode: a per-item batch resolver with raise-on-error enabled. The first failing item ends the batch.
- Graceful mode: a per-item batch resolver with raise-on-error disabled. Each failing item contributes an empty value (None) at its position.
- Whole-response replacement: the handler's return value is returned as the result of the entry point, in place of the value or list the resolver would have produced.

## Workflows
1. Handlers are registered on an AppSyncResolver instance before events are resolved, typically at module import.
2. The entry point sets the lambda context references as it does today, then runs dispatch inside a guarded region.
3. Dispatch decodes the event. A list is a batch; anything else is a single event. The decoded event or events are stored as the current event state as today, and the matching single or batch path runs.
4. No exception: the existing post-dispatch behavior runs (the context is cleared unless the response is a coroutine), and the response is returned.
5. Exception inside the guarded region: look up a handler by the exception's concrete class, then by its base classes in method-resolution order. If one is found, call it with the exception instance and return its result immediately as whole-response replacement. On this path the post-dispatch context-clear step is skipped, matching the reference. If none is found, re-raise the original exception unchanged.
6. Batch outcomes:
   a. Aggregate: the resolver is called once with the whole batch. An exception from it is routed as in step 5. If it returns normally with a non-list value, the invalid-batch-response error is raised inside the guarded region and is routable like any other exception. Handler output is never checked against the list type.
   b. Per-item, raise-on-error: items are processed in order. The first exception stops processing and is routed as in step 5, so the handler's value is the entire result.
   c. Per-item, graceful, synchronous and asynchronous: each item failure is caught inside batch processing and yields an empty value at that item's position. Handlers are not invoked for these failures, and the batch returns a list.
   d. Per-item, raise-on-error, asynchronous: all item coroutines run concurrently; the first exception that propagates is routed as in step 5.
   e. No batch resolver found: the not-found error is raised inside the guarded region and is routable.
7. Single synchronous resolver: a resolver exception, or a missing single resolver (a value error raised inside the guarded region), is routable.
8. Single async resolver: the coroutine is returned to the caller before it runs, so its exceptions are not routed.

## Data model
- Each AppSyncResolver instance owns a mapping from exception class to handler callable. The mapping starts empty when the instance is constructed, after base initialization.
- Keys are exception classes. Registering a class that already has a handler replaces that handler.
- Registering a list of classes stores the same handler under each class in the list.
- The mapping is per-instance state. The Router class-level state (current event, current batch event, lambda context) is unchanged.

## API contracts
- Registration: a method named exception_handler on AppSyncResolver. Input: one exception class, or a list of exception classes. Output: a decorator that registers the decorated callable for the given class or classes and returns that same callable unchanged.
- Handler call: the handler is invoked with exactly one positional argument, the caught exception instance. Its return value becomes the entire result of the entry point. The return value is not validated, wrapped, or reshaped in any mode, including batch.
- Lookup: a private method on AppSyncResolver that takes an exception type and returns the registered handler or nothing. It checks the type first, then its base types in method-resolution order, so the most specific registered class wins.
- Handler exceptions propagate to the caller of the entry point.
- Existing batch registration defaults (unchanged, stated here because per-item behavior depends on them): the batch resolver and async batch resolver registration methods default raise-on-error to off and aggregate to on. A batch resolver runs in per-item mode only when aggregate is explicitly turned off. Aggregate is therefore the default batch mode, and per-item tests must turn it off explicitly.
- Unchanged: the entry point's signature, the resolver, batch resolver, and async batch resolver registration methods, and the Router base's public surface. Exception registration is not exposed on Router.

## Module architecture
- All production changes are confined to the AppSyncResolver class in the AppSync module of the event handler package. No new module is created, and the graphql_appsync package is not changed.
- Exception routing happens at exactly one place: the guarded region of the entry point, which wraps both the single and the batch branch. That boundary is the only place that looks up or calls handlers.
- The single-resolver helper, the synchronous and asynchronous batch helpers, and the batch dispatch helper do not route exceptions or look up handlers. They keep their existing error policy. Graceful per-item handling stays in the batch helpers.
- include_router merges resolvers exactly as it does today and does not merge handlers.

## Implementation constraints
- Resolver arguments must reach the user's resolver unchanged. Do not route resolver invocation through an intermediate helper that accepts the event's argument mapping as keyword pass-through alongside its own named parameters. A GraphQL argument whose name matches a helper parameter (for example one named func or self) must still work.
- Do not add any name to the resolver invocation path that could collide with user-defined GraphQL argument names.
- The aggregate list check applies only to the resolver's own return value. It must not be applied to, and must not reject, handler output.
- Batch result shapes are unchanged. Handler output is never inserted into per-item results.
- The registration decorator must not add public names beyond exception_handler.

## Dependencies
- No new third-party or internal dependencies and no new imports. The reference change uses only the module's existing imports.

## Naming
- Public: exception_handler.
- Private: the per-instance mapping and the lookup method use the module's leading-underscore convention for internal state. The reference names are _exception_handlers and _lookup_exception_handler.
- The registration parameter is named exc_class.
- Inside the entry point, the caught exception is bound to the name exp, as in the reference.
- Identifiers in new test functions, test resolvers, and the new example file must not shadow Python builtins. In particular, do not name a parameter id. The repository's lint configuration enables the builtin-shadowing rules, and its per-directory exemptions for tests and examples do not cover them.
- If a test resolver needs a GraphQL field argument named id, the function that declares it carries the same lint-suppression comment (the rules AA03 and VNE003) that the sibling AppSync test functions declaring id use in the same module. Otherwise, choose a different parameter name.

## Error handling
- Unmatched exceptions are re-raised unchanged, with the same type and original traceback. No new exception types are introduced.
- Decoding failures and missing-resolver errors follow the same rule: routed if a handler matches, otherwise raised as today.
- Exceptions raised by a handler are not routed again.
- Graceful-mode per-item failures keep their existing debug logging and yield empty values; they do not raise.

## Logging
- Add no new log statements on the exception path. The reference adds none.
- Do not read identifying attributes (such as a name) from handler callables for log messages. Some callables, such as partial objects, do not have them. An attribute read inside an eagerly evaluated log message on the handling path raises an error that replaces the handled outcome.

## Documentation
- Add a section titled Exception handling to the AppSync event handler documentation. Place it after the Split operations with Router section and before the Batch processing section.
- Describe the decorator in general terms: it handles any Python exception and accepts one class or a list of classes. Do not state batch-specific outcomes in the docs.
- Include the sample with the documentation's existing include mechanism, from a new example file in the existing GraphQL examples directory. The sample must not be inlined.
- The sample's resolver takes no parameters, as the reference sample's resolver does, so the sample needs no argument names and no lint suppression.
- The sample's highlighting covers the handler's registration decorator, its definition, and its body through the return statement, plus the resolver's definition line. It does not highlight the resolver's decorator line. The reference highlights the handler block and the resolver definition line only.
- Add a warning admonition stating that exception handling is not supported for async single resolvers.
- Comments in code changes describe only the behavior of the code they annotate, in terms of this module. A comment must not cite another resolver (including the HTTP resolver) or the reference implementation as precedent. In particular, the HTTP resolver clears context after every invocation, including after handled exceptions, so no comment may say the HTTP resolver skips context clearing. A comment that explains why the handled path skips context clearing must describe AppSync's own dispatch behavior.
- The private lookup method's docstring uses the same section layout (parameters and returns sections) as the public registration method's docstring.

## Reliability
- A handled exception returns before the post-dispatch context-clear step, as in the reference. Unhandled exceptions leave context handling as it is today.
- Items in graceful mode are isolated: one failing item does not change the results of other items.
- In raise-on-error mode, processing stops at the first failing item, and the handler's value replaces the whole response.

## Maintainability
- The list branch of the registration method is marked with the repository's coverage-exclusion pragma comment, as the reference does. No test is required for the list branch.

## Compatibility
- The package declares Python 3.8 as its minimum supported version, and CI runs the test suite on 3.8. Every new line of code and test must import and run on 3.8.
- Production module annotations rely on the module's existing deferred-annotation import, so they may use the built-in generic forms already used in that module.
- Test modules do not have a deferred-annotation import. Annotations in new test helpers and test resolvers must not subscript built-in generic types (for example list, dict, or type) because those are evaluated at import time on 3.8. They must use the typing generics that the test module already imports.
- With no handlers registered, every event shape behaves as it does today, including graceful and raise-on-error batch resolvers.
- The Router base's public behavior and existing decorators are unchanged.
- Async single resolvers behave as they do today.

## Behavioral acceptance criteria
1. A single synchronous resolver that raises a registered exception returns the handler's result.
2. A single event naming a field with no resolver raises a value error; when a handler is registered for that class, the handler's result is returned.
3. Per-item, raise-on-error (batch registered with aggregate off and raise-on-error on): for a three-item batch in which every item raises, with a handler registered for the raised class, the handler's return value is the entire result, not a list.
4. Per-item, graceful (batch registered with aggregate off and raise-on-error off), with the same handler registered: the result is a list of three empty values, and the handler is not invoked.
5. Aggregate (default) synchronous batch whose resolver raises: a dict-returning handler's value is the result, and no invalid-batch-response error is raised.
6. Aggregate (default) batch resolver that returns a non-list with no exception: the invalid-batch-response error is raised when no handler matches it.
7. Per-item, raise-on-error, asynchronous (aggregate off, raise-on-error on): the handler's value is the entire result.
8. Per-item, graceful, asynchronous (aggregate off, raise-on-error off): each failing item yields an empty value, and no handler is invoked.
9. A subclass is routed by the handler registered for its nearest registered base class, and the choice between handlers follows method-resolution order. Two cases must be distinguished: (a) a subclass with no handler of its own, whose base class has a handler, is handled by the base class's handler; (b) when both a base class and a subclass have handlers, the subclass's handler is used.
10. An exception with no matching handler propagates unchanged.
11. A handler that itself raises causes that exception to propagate.
12. An exception from a single async resolver is not routed to a handler.
13. Registering a list of classes routes each listed class to the same handler.
14. The decorated name still refers to the original callable.
15. A batch resolver that cannot be found raises the not-found error when no handler matches it; when a handler matches, the handler's result is the response.

## Test requirements
- Add the new tests to the existing AppSync test modules under tests/functional/event_handler/required_dependencies/appsync/. Batch cases go in the batch module and single cases go in the single module. Do not create a new test module.
- Each new test uses the same GIVEN / WHEN / THEN comment markers used in those modules.
- Cover at least acceptance criteria 1, 3, 4, 5, 6, 7, 9, and 10. Criterion 9 requires both of its cases (subclass fallback to a base handler, and subclass handler overriding a base handler) to be exercised by separate tests.
- Every per-item batch test must explicitly turn aggregate off in its batch registration, since aggregate is the default. Tests for aggregate behavior rely on the default and must not turn it off. A batch test that does not turn aggregate off is an aggregate test and must be set up and named as one.
- Test names and comments must match what the test sets up and exercises. A test whose name says no handler applies must not register a handler for the exception it raises. A test whose name says subclass fallback must not register a handler on the subclass.
- Assert exact values: the handler's return value, and the three-empty-value list for graceful mode.
- Existing batch and single tests must continue to pass.
- Before finishing, check each new test function's parameter names against the builtin-shadowing rule in Naming. Any new test resolver parameter named id must carry the suppression comment that its sibling functions in the same module use, or be renamed.
- Before finishing, check every annotation in new test helpers and test resolvers against the test-module rule in Compatibility. Replace any built-in generic subscript (for example a list-of-dict return annotation) with the typing generic the module already imports, or remove the annotation.
