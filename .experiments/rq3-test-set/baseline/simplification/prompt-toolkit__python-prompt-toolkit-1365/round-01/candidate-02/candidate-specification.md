## Goals
- Let a caller merge several completers and remove duplicate completions from the merged result. Two completions are duplicates when applying them produces the same document text.
- Drop completions that leave the document unchanged when applied.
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
- Changing how the application renders or applies completions.
- Requiring new tests.

## Terminology
- Wrapped completer: the completer whose completions a wrapper passes through or filters.
- Applied text: for a document and one completion, the string the document would contain after the completion is inserted. Build it from three parts: the document text before the position formed by the cursor position plus the completion's start position (zero or negative), then the completion's text, then the document text from the cursor position to the end.
- No-op completion: a completion whose applied text equals the original document text.
- Duplicate completion: a completion whose applied text equals the applied text of an earlier completion kept during the same call.
- Filter: a boolean or a filter object. A boolean converts to a filter through the existing conversion used by prompt_toolkit filters.

## Workflows
DeduplicateCompleter, synchronous path:
1. At the start of each call, create an empty collection of applied-text strings. It belongs to that call only.
2. Iterate the wrapped completer's completions in its order, lazily, one at a time.
3. For each completion, compute its applied text from the document passed to this call.
4. If the applied text equals the document text, skip the completion.
5. If the applied text is already in the collection, skip the completion.
6. Otherwise add the applied text to the collection and yield the original completion object unchanged.
Kept completions appear in first-seen order.

DeduplicateCompleter, asynchronous path:
- It produces the same completions, in the same order, as the synchronous path, using no separate algorithm. The asynchronous interface comes from the base Completer behavior, which iterates the synchronous results.

ConditionalCompleter:
- Evaluate the filter when iteration begins, not at construction and not when the completion-request method is called. The synchronous path must be a generator so that calling the method alone does not evaluate the filter.
- If the filter is true, yield every completion from the wrapped completer in original order. The asynchronous path does the same using the wrapped completer's asynchronous results.
- If the filter is false, yield nothing.

merge_completers:
- With deduplicate absent or false, return the same merged completer as before.
- With deduplicate true, build the same merged completer, then return a DeduplicateCompleter wrapping it. Duplicate removal therefore applies after merging.

## Data model
- The duplicate-tracking state is a collection of applied-text strings, local to one call. It is not stored on the wrapper and not shared between calls or between the synchronous and asynchronous paths.
- Never place Completion objects in a hash-based collection or compare them for duplicate detection. Completion defines a hash over its text, start position, display, and meta fields, but the hash fails at call time: the display field is formatted text, a list-based type with no hash, so hashing any Completion raises a type error.
- Completion's existing equality and hash behavior is unchanged.
- DeduplicateCompleter holds exactly one wrapped completer.
- ConditionalCompleter holds the wrapped completer and the filter normalized to a filter object.

## API contracts
- DeduplicateCompleter: a Completer subclass constructed from one wrapped Completer. Its synchronous method yields the original Completion objects from the wrapped completer.
- ConditionalCompleter: a Completer subclass constructed from a wrapped Completer and a filter. The filter parameter accepts a boolean or a filter object (the FilterOrBool type). It stores the normalized filter.
- merge_completers: accepts the existing sequence of completers plus one optional boolean keyword, deduplicate, defaulting to false. The declared return type is Completer, broader than the previous concrete merged-completer type. When deduplicate is false, the returned object is the same kind of merged completer as before.
- ConditionalCompleter repr: the class name, then the wrapped completer's repr, then "filter=" followed by the filter's repr.
- Exports: DeduplicateCompleter and ConditionalCompleter are importable from the completion package and listed in its public names. ConditionalCompleter is also listed in the base completion module's public names. DeduplicateCompleter is not listed there.

## Module architecture
- DeduplicateCompleter lives in a new module named deduplicate in the completion package, not in the base module.
- ConditionalCompleter lives in the base completion module, after DynamicCompleter and before the merged-completer class.
- merge_completers stays in the base completion module.
- The completion package's initialization module re-exports both new names.
- Dependency direction: the deduplicate module imports the base completion types and the Document type. The base module must not import the deduplicate module at load time. Its only reference to DeduplicateCompleter is the deferred import in merge_completers.

## Implementation constraints
- Do not hash, compare, or store Completion objects to detect duplicates. Key detection on applied-text strings only.
- Do not change Completion's equality or hash behavior to work around this.
- Compute applied text from the document passed into the current call. Do not create modified copies of the document or its state.
- In the base module, import the filter conversion names at load time. In the deduplicate module, import base types at load time.
- Inside merge_completers, import the deduplicate module only when deduplicate is true.
- Yield lazily. Do not collect wrapped completions into a list first.
- Yield the original completion objects, not new ones.

## Dependencies
- The only in-repository dependency added is the prompt_toolkit filters module (FilterOrBool and the conversion function) used by ConditionalCompleter.
- Standard-library typing names may be used for annotations.
- No new third-party packages or package declarations.

## Compatibility
- merge_completers without the keyword, or with it false, behaves as before, including the returned merged completer's type.
- Existing public names and Completion behavior are unchanged.
- The broadened return annotation is type-level only; callers relying on the concrete type still receive it when deduplicate is false.

## Maintainability
- Every import list and public-names list the change touches keeps the order that the repository's isort configuration (black profile, run in CI) produces. Insert new names at their sorted position, not at the end. In the base import list, the reference order is completion, conditional, dummy, dynamic, thread, and so on, sorted.
- Format new and changed code in repository black style. Do not add parentheses around an expression that fits on one line without them.

## Documentation
- The DeduplicateCompleter class docstring must state the rule in terms of applied document text: completions are duplicates when they produce the same document text when applied, the first unique completion is kept, and completions with no effect are dropped.
- The merge_completers docstring must document the deduplicate parameter and its effect.
- The ConditionalCompleter docstring must document the completer and filter parameters.
- Inline comments must describe actual behavior. Do not describe Completion objects as unhashable without qualification (their hash exists but fails because of the display field). Do not describe the filter as evaluated at iteration time unless the implementation does so.

## Behavioral acceptance criteria
Positions are start positions relative to the cursor.
1. Empty document, cursor at zero. Merge WordCompleter over [hello, world, abc, def] with WordCompleter over [xyz, xyz, abc, def]. Without deduplicate: 8 completions. With deduplicate: exactly 5, in the order hello, world, abc, def, xyz.
2. Document "hello", cursor at end. WordCompleter over [hello], deduplicate on: 0 completions. The completion reproduces "hello", so it is a no-op.
3. Document "ab", cursor at end. Completer A yields "abc" at start position -2, applied text "abc". Completer B yields "c" at start position 0, also "abc". With deduplicate, only A's completion is kept.
4. Document "fo", cursor at end. Completer A yields "foo" at start position -2, applied text "foo". Completer B yields "foo" at start position 0, applied text "fofoo". The applied results differ, so both are kept.
5. ConditionalCompleter with a false filter yields nothing. With a true filter it yields every wrapped completion in order, on both synchronous and asynchronous paths.
6. With deduplicate on, the asynchronous path yields the same sequence as the synchronous path for the same input.
7. Without deduplicate, merge_completers yields the same completions as before the change.
8. Calling the synchronous completion method of a ConditionalCompleter without iterating its result does not evaluate the filter. The filter is evaluated on first iteration.

## Test requirements
- No test changes are required. Criterion 1 gives the expected counts (8 without deduplication, 5 with it) and is the reference scenario if a test is written.
