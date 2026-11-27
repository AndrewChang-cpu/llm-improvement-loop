# Deduplicating completer and conditional completer for prompt_toolkit completion

## API contracts
- ConditionalCompleter subclasses Completer. Its constructor takes completer (a Completer), then filter (FilterOrBool), in that order.
- It stores completer as the completer attribute and to_filter(filter) as the filter attribute. to_filter raises TypeError for values that are neither bool nor Filter.
- Its repr is "ConditionalCompleter(%r, filter=%r)" applied to the wrapped completer and the stored filter.
- get_completions yields the wrapped completer's completions unchanged when the stored filter is true. Otherwise it yields nothing and never calls the wrapped completer.
- get_completions_async follows the same rule, iterating the wrapped completer's get_completions_async.
- DeduplicateCompleter subclasses Completer. Its one constructor parameter, completer, is stored as the completer attribute.
- It yields the wrapped completer's Completion objects unchanged, in original order, and creates no new ones.
- Applied text, as labeled pseudocode:
  applied = text[0 : cursor + start_position] + completion.text + text[cursor : ]
  where text is document.text and cursor is document.cursor_position. The suffix always starts at cursor, not cursor + start_position.
- Completions with equal applied texts are duplicates; only the first of each group is yielded.
- A completion whose applied text equals document.text is dropped.
- DeduplicateCompleter overrides only get_completions; get_completions_async is inherited and drives it.
- merge_completers takes completers, then deduplicate: a bool defaulting to False, positional-or-keyword. Its return annotation changes from _MergedCompleter to Completer.
- With False, it returns the unchanged _MergedCompleter. With True, it returns a DeduplicateCompleter wrapping a _MergedCompleter of the same completers.

## Workflows
1. Each get_completions call on DeduplicateCompleter starts with an empty applied-text set.
2. For each completion, compute the applied text. Drop it if it equals document.text (checked first), or if it is already in the set.
3. ConditionalCompleter evaluates its filter when iteration begins, not at construction.
4. Example: with document text "he" and cursor at end, Completion("hello", -2) and Completion("llo", 0) both apply to "hello", so only the first is yielded. Completion("he", -2) is dropped as a no-op.

## Implementation constraints
- Deduplicate by applied-text strings only. Do not hash or compare Completion objects, because their display is a formatted-text list and hash() raises TypeError. Do not dedup by completion.text alone.
- The duplicate set is typed as set of str.
- Use the existing to_filter helper and the FilterOrBool type from prompt_toolkit.filters. Add no dependencies beyond typing and prompt_toolkit.
- Do not change Completion, its equality or hash, or _MergedCompleter.
- Format with Black, line length 88.

## Module architecture
- New file completion/deduplicate.py contains DeduplicateCompleter. Its __all__ lists only "DeduplicateCompleter".
- deduplicate.py imports Iterable and Set from typing, Document from prompt_toolkit.document, and CompleteEvent, Completer, Completion from .base.
- completion/base.py: place ConditionalCompleter between DynamicCompleter and _MergedCompleter.
- completion/base.py: import FilterOrBool and to_filter from prompt_toolkit.filters, between the eventloop and formatted_text imports.
- completion/base.py __all__: add "ConditionalCompleter" after "CompleteEvent". Do not add DeduplicateCompleter there.
- merge_completers imports DeduplicateCompleter from .deduplicate only inside the deduplicate branch; a module-level import creates a cycle.
- completion/__init__.py: add ConditionalCompleter to the .base import list alphabetically. Import DeduplicateCompleter from .deduplicate between the .base and .filesystem imports.
- completion/__init__.py __all__: add "ConditionalCompleter" after "CompleteEvent", and a "# Deduplicate" group holding "DeduplicateCompleter" after the WordCompleter group.

## Documentation
- DeduplicateCompleter docstring: removes duplicates, keeps only the first unique completions, and defines duplicates by equal resulting document text.
- ConditionalCompleter docstring: enables or disables the wrapped completer by a condition; documents completer and filter.
- merge_completers docstring: add a deduplicate entry stating that True wraps the result in a DeduplicateCompleter.

## Test requirements
- Add test_deduplicate_completer to tests/test_completion.py after test_nested_completer. Do not modify existing tests.
- Merge WordCompleter(["hello", "world", "abc", "def"]) with WordCompleter(["xyz", "xyz", "abc", "def"]) via merge_completers, using Document("") and CompleteEvent().
- With deduplicate False, expect 8 completions; with True, expect 5.
