## Goals
- Let a caller merge several completers and remove duplicate completions from the merged result, where "duplicate" means the completion would produce the same document text as an earlier completion when applied.
- Drop completions that would leave the document unchanged when applied.
- Provide a wrapper that enables or disables a completer based on a filter.
- Expose duplicate removal as an opt-in keyword on the existing merge entry point. The default merge behavior must not change.

## Scope
In scope:
- A new DeduplicateCompleter wrapper.
- A new ConditionalCompleter wrapper.
- A deduplicate keyword on merge_completers.
- Package-level exports for both new wrappers.

Out of scope:
- Changing the equality or hashing behavior of Completion.
- Changing WordCompleter, the other existing completers, ThreadedCompleter, DynamicCompleter, or the Completion display model.
- Changing how completions are rendered or applied by the application.
- Requiring new tests (see Test requirements).

## Terminology
- Wrapped completer: the completer whose completions a wrapper passes through or filters.
- Applied text: for a document and one completion, the string the document would contain after the completion is inserted. It is built from three parts: the document text before the position formed by the cursor position plus the completion's start position (start position is zero or negative); then the completion's text; then the document text from the cursor position to the end.
- No-op completion: a completion whose applied text equals the original document text.
- Duplicate completion: a completion whose applied text equals the applied text of an earlier completion that was kept during the same call.
- Filter: a boolean or a filter object. A boolean is converted to a filter through the existing conversion used by prompt_toolkit filters.

## Workflows
DeduplicateCompleter, synchronous path:
1. At the start of each call, create an empty collection of applied-text strings. It belongs to this call only.
2. Iterate the wrapped completer's completions in the order the wrapped completer produces them. Consume them lazily, one at a time.
3. For each completion, compute its applied text from the document passed to this call.
4. If the applied text equals the document text, skip the completion. It is a no-op.
5. If the applied text is already in the collection, skip the completion.
6. Otherwise add the applied text to the collection and yield the original completion object unchanged.
The kept completions appear in first-seen order.

DeduplicateCompleter, asynchronous path:
- It produces the same completions, in the same order, as the synchronous path. It does not use a separate algorithm. The asynchronous interface is obtained from the base Completer behavior, which iterates the synchronous results.

ConditionalCompleter:
- The filter is evaluated when iteration begins on each request, not when the wrapper is constructed and not when the completion-request method is called. The synchronous path must be structured so that its body runs only on iteration (a generator), so that calling the method alone does not evaluate the filter.
- If the filter is true, yield every completion from the wrapped completer in its original order. The asynchronous path does the same using the wrapped completer's asynchronous results.
- If the filter is false, yield nothing.

merge_completers:
- With deduplicate absent or false, return the same merged completer as before, built from the given completers.
- With deduplicate true, build the same merged completer, then return a DeduplicateCompleter wrapping it. Duplicate removal is therefore applied after the completers are merged.

## Data model
- The duplicate-tracking state is a collection of applied-text strings. It is local to one call. It is not stored on the wrapper instance and is not shared between calls, or between the synchronous and asynchronous paths.
- Completion objects are never placed into a hash-based collection or compared for duplicate detection. Completion does define a hash method over its text, start position, display, and meta fields, but that method fails at call time: the display field is always a formatted-text value, which is a list-based type with no hash, so hashing any Completion raises a type error. The observed failure was a membership test against a set of Completion objects.
- Completion's existing equality and hash behavior is unchanged.
- DeduplicateCompleter holds exactly one wrapped completer.
- ConditionalCompleter holds the wrapped completer and the filter normalized to a filter object.

## API contracts
- DeduplicateCompleter: a Completer subclass constructed from one wrapped Completer. Its synchronous method yields Completion objects, each the original object from the wrapped completer.
- ConditionalCompleter: a Completer subclass constructed from a wrapped Completer and a filter. The filter parameter accepts a boolean or a filter object (the FilterOrBool type). It stores the normalized filter.
- merge_completers: accepts the existing sequence of completers plus one optional keyword parameter named deduplicate. The parameter is a boolean and defaults to false. The declared return type is Completer, which is broader than the previous concrete merged-completer type. When deduplicate is false, the returned object is the same kind of merged completer as before.
- ConditionalCompleter's repr: the class name, then the repr of the wrapped completer, then "filter=" followed by the repr of the filter.
- Exports: DeduplicateCompleter and ConditionalCompleter are importable from the completion package and listed in its public names. ConditionalCompleter is also listed in the public names of the completion base module. DeduplicateCompleter is not listed there.

## Module architecture
- DeduplicateCompleter lives in a new module in the completion package named deduplicate. It is not defined in the base module.
- ConditionalCompleter lives in the completion base module, placed after DynamicCompleter and before the merged-completer class.
- merge_completers stays in the completion base module.
- The completion package's initialization module re-exports both new names.
- Dependency direction: the deduplicate module imports the base completion types and the Document type. The base module must not import the deduplicate module when it loads. The only reference to DeduplicateCompleter inside the base module is the deferred import in merge_completers.

## Implementation constraints
- Do not hash, compare, or store Completion objects to detect duplicates. Key duplicate detection on applied-text strings only.
- Do not change Completion's equality or hash behavior to work around this.
- Compute applied text from the document passed into the current call. Do not create modified copies of the document or its state.
- In the base module, import the filter conversion names at module load time. In the deduplicate module, import the base types at module load time.
- Inside merge_completers, import the deduplicate module only when deduplicate is true.
- Yield lazily. Do not collect all wrapped completions into a list before yielding.
- Yield the original completion objects. Do not create new completion objects.

## Dependencies
- The only in-repository dependency added is the prompt_toolkit filters module (FilterOrBool and the conversion function) used by ConditionalCompleter.
- Standard-library typing names may be used for annotations.
- No new third-party packages and no new package declarations.

## Compatibility
- merge_completers called without the keyword, or with it false, behaves as before, including the type of the returned merged completer.
- Existing public names and existing Completion behavior are unchanged.
- The broadened return annotation is a type-level change only; callers that depended on the concrete merged type still receive it when deduplicate is false.

## Maintainability
- Each import list and each public-names list that the change touches keeps the order that the repository's import sorter (isort with the black profile, as run in CI) would produce. New names are inserted at their sorted position, not appended or placed at the end of a group. The reference orders the base import list as the completion, conditional, dummy, dynamic, thread names, and so on, in sorted order.
- New and changed code is formatted to match the repository's black style. Do not wrap an expression in parentheses when the statement fits on one line without them.

## Documentation
- The DeduplicateCompleter class docstring must state the duplicate rule in terms of applied document text: completions are duplicates when they result in the same document text when applied, the first unique completion is kept, and completions with no effect are dropped.
- The merge_completers docstring must document the deduplicate parameter and its effect.
- The ConditionalCompleter docstring must document the completer parameter and the filter parameter.
- Inline comments must describe the code's actual behavior. A comment must not state a fact the code contradicts. In particular, do not describe Completion objects as unhashable without qualification (they define a hash that fails because of the display field), and do not describe the filter as evaluated at iteration time unless the implementation evaluates it only when iteration begins.

## Behavioral acceptance criteria
Each example below follows from the reference behavior. Positions are start positions relative to the cursor.
1. Empty document with the cursor at zero. Merge WordCompleter over [hello, world, abc, def] with WordCompleter over [xyz, xyz, abc, def]. Without deduplicate, 8 completions. With deduplicate, exactly 5, in the order hello, world, abc, def, xyz.
2. Document "hello" with the cursor at the end. WordCompleter over [hello], deduplicate on. Result: 0 completions. The single completion produces "hello" again, so it is a no-op and is dropped.
3. Document "ab" with the cursor at the end. Completer A yields text "abc" at start position -2, giving applied text "abc". Completer B yields text "c" at start position 0, also giving "abc". With deduplicate, only A's completion is kept.
4. Document "fo" with the cursor at the end. Completer A yields "foo" at start position -2, giving "foo". Completer B yields "foo" at start position 0, giving "fofoo". The applied results differ, so both are kept.
5. ConditionalCompleter with a false filter yields nothing. With a true filter it yields every wrapped completion in order, on both the synchronous and asynchronous paths.
6. With deduplicate on, the asynchronous path yields the same sequence as the synchronous path for the same input.
7. Without deduplicate, merge_completers yields the same completions as before the change.
8. Calling the synchronous completion method of a ConditionalCompleter without iterating its result does not evaluate the filter. The filter is evaluated on the first iteration.

## Test requirements
- No test changes are required for this specification. The example in criterion 1 gives the expected counts (8 without deduplication, 5 with it) and is the reference scenario, if a test is written.
