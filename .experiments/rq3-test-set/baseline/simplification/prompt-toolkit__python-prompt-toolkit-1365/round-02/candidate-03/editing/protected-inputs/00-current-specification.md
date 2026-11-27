## Goals
- Let callers merge several completers and remove duplicate completions from the merged result. A completion is a duplicate when applying it yields the same document text as an earlier kept completion.
- Drop completions that leave the document unchanged when applied.
- Provide a wrapper that enables or disables a completer based on a filter.
- Expose duplicate removal as an opt-in keyword on the existing merge entry point. Default merge behavior must not change.

## Scope
In scope: a new DeduplicateCompleter wrapper, a new ConditionalCompleter wrapper, a deduplicate keyword on merge_completers, and package-level exports for both wrappers.

Out of scope: changing Completion equality or hashing; changing WordCompleter, other existing completers, ThreadedCompleter, DynamicCompleter, or the Completion display model; changing how the application renders or applies completions; requiring new tests.

## Terminology
- Wrapped completer: the completer whose completions a wrapper passes through or filters.
- Applied text: for a document and one completion, the text the document would contain after inserting the completion. Build it from three parts: document text before the position (cursor position plus the completion's start position, which is zero or negative), then the completion's text, then document text from the cursor position to the end.
- No-op completion: a completion whose applied text equals the original document text.
- Duplicate completion: a completion whose applied text equals that of an earlier completion kept during the same call.
- Filter: a boolean or filter object. Convert a boolean with the existing conversion used by prompt_toolkit filters.

## Workflows
DeduplicateCompleter, synchronous path:
1. At the start of each call, create an empty collection of applied-text strings local to that call.
2. Iterate the wrapped completer's completions in its order, lazily, one at a time.
3. Compute each completion's applied text from the document passed to this call.
4. Skip the completion if its applied text equals the document text (no-op).
5. Skip it if its applied text is already in the collection.
6. Otherwise add the applied text to the collection and yield the original completion object unchanged.
Kept completions appear in first-seen order.

DeduplicateCompleter, asynchronous path: produces the same completions in the same order as the synchronous path, with no separate algorithm. The base Completer provides this by iterating the synchronous results.

ConditionalCompleter:
- Evaluate the filter when iteration begins on each request, not at construction and not when the completion-request method is called. The synchronous path must be a generator so that calling the method alone does not evaluate the filter.
- If the filter is true, yield every completion from the wrapped completer in original order. The asynchronous path does the same using the wrapped completer's asynchronous results.
- If the filter is false, yield nothing.

merge_completers:
- With deduplicate absent or false, return the same merged completer as before, built from the given completers.
- With deduplicate true, build the same merged completer, then return a DeduplicateCompleter wrapping it. Duplicate removal therefore happens after merging.

## Data model
- Duplicate-tracking state is a collection of applied-text strings, local to one call. It is not stored on the wrapper and not shared between calls or between the synchronous and asynchronous paths.
- Never place Completion objects in a hash-based collection or compare them for duplicate detection. Completion defines a hash over text, start position, display, and meta, but hashing raises a type error because display is a formatted-text list, which has no hash. Completion's equality and hash behavior stays unchanged.
- DeduplicateCompleter holds exactly one wrapped completer.
- ConditionalCompleter holds the wrapped completer and the filter normalized to a filter object.

## API contracts
- DeduplicateCompleter: a Completer subclass constructed from one wrapped Completer. Its synchronous method yields the original Completion objects from the wrapped completer.
- ConditionalCompleter: a Completer subclass constructed from a wrapped Completer and a filter. The filter parameter accepts a boolean or a filter object (the FilterOrBool type) and is stored normalized.
- merge_completers: accepts the existing sequence of completers plus one optional boolean keyword named deduplicate, default false. The declared return type is Completer, broader than the previous concrete merged-completer type. When deduplicate is false, the returned object is the same kind of merged completer as before.
- ConditionalCompleter repr: the class name, then the wrapped completer's repr, then "filter=" followed by the filter's repr.
- Exports: DeduplicateCompleter and ConditionalCompleter are importable from the completion package and listed in its public names. ConditionalCompleter is also listed in the base completion module's public names. DeduplicateCompleter is not listed there.

## Module architecture
- DeduplicateCompleter lives in a new module named deduplicate in the completion package, not in the base module.
- ConditionalCompleter lives in the base completion module, after DynamicCompleter and before the merged-completer class. merge_completers stays in the base module.
- The completion package's initialization module re-exports both names.
- Dependency direction: the deduplicate module imports the base completion types and Document. The base module must not import the deduplicate module at load time. Its only reference to DeduplicateCompleter is the deferred import in merge_completers.

## Implementation constraints
- Detect duplicates only with applied-text strings. Never hash, compare, or store Completion objects for this, and do not change Completion's equality or hash to work around it.
- Compute applied text from the document passed into the current call. Do not create modified copies of the document or its state.
- In the base module, import the filter conversion names at load time. In the deduplicate module, import base types at load time.
- Inside merge_completers, import the deduplicate module only when deduplicate is true.
- Yield lazily. Do not collect wrapped completions into a list first.
- Yield the original completion objects. Do not create new ones.

## Dependencies
- The only in-repository dependency added is the prompt_toolkit filters module (FilterOrBool and the conversion function) used by ConditionalCompleter.
- Standard-library typing names may be used for annotations.
- No new third-party packages or package declarations.

## Compatibility
- merge_completers without the keyword, or with it false, behaves as before, including the returned merged completer's type.
- Existing public names and Completion behavior are unchanged. The broadened return annotation is type-level only.

## Maintainability
- Keep import lists and public-names lists in isort order (isort with the black profile, as run in CI). Insert new names at their sorted position. The reference orders the base import list as completion, conditional, dummy, dynamic, thread names, and so on.
- Format new and changed code in black style. Do not wrap an expression in parentheses when the statement fits on one line without them.

## Documentation
- The DeduplicateCompleter docstring states the rule in applied-text terms: completions yielding the same document text are duplicates, the first unique one is kept, and no-effect completions are dropped.
- The merge_completers docstring documents the deduplicate parameter and its effect.
- The ConditionalCompleter docstring documents the completer and filter parameters.
- Inline comments describe actual behavior. Do not call Completion objects unhashable without qualification (they define a hash that fails because of display). Do not describe the filter as evaluated at iteration time unless it is evaluated only when iteration begins.

## Behavioral acceptance criteria
Positions are start positions relative to the cursor.
1. Empty document, cursor at zero. Merge WordCompleter over [hello, world, abc, def] with WordCompleter over [xyz, xyz, abc, def]. Without deduplicate: 8 completions. With deduplicate: exactly 5, in order hello, world, abc, def, xyz.
2. Document "hello", cursor at end. WordCompleter over [hello], deduplicate on: 0 completions. The completion yields "hello" again, so it is a no-op.
3. Document "ab", cursor at end. Completer A yields "abc" at start position -2 (applied text "abc"). Completer B yields "c" at start position 0 (also "abc"). With deduplicate, only A's completion is kept.
4. Document "fo", cursor at end. Completer A yields "foo" at -2 (applied text "foo"). Completer B yields "foo" at 0 (applied text "fofoo"). Both are kept.
5. ConditionalCompleter with a false filter yields nothing. With a true filter it yields every wrapped completion in order, on both synchronous and asynchronous paths.
6. With deduplicate on, the asynchronous path yields the same sequence as the synchronous path.
7. Without deduplicate, merge_completers yields the same completions as before the change.
8. Calling the synchronous completion method of a ConditionalCompleter without iterating its result does not evaluate the filter. The filter is evaluated on first iteration.

## Test requirements
- No test changes are required. Criterion 1 gives the reference scenario and expected counts (8 without deduplication, 5 with it) if a test is written.
