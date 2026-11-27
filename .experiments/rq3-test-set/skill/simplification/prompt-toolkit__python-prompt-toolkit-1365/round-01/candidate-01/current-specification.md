# Deduplicating completer and conditional completer for prompt_toolkit completion

## API contracts
- ConditionalCompleter subclasses Completer. Constructor parameters are completer (a Completer), then filter (FilterOrBool), in that order.
- The constructor stores completer as the completer attribute and to_filter(filter) as the filter attribute. A value that is neither bool nor Filter raises TypeError, raised by to_filter.
- ConditionalCompleter repr is the literal format "ConditionalCompleter(%r, filter=%r)" applied to the wrapped completer and the stored filter.
- ConditionalCompleter.get_completions yields the wrapped completer's completions unchanged when the stored filter is true. Otherwise it yields nothing and never calls the wrapped completer.
- ConditionalCompleter.get_completions_async follows the same rule, iterating the wrapped completer's get_completions_async.
- DeduplicateCompleter subclasses Completer. Its constructor takes one parameter, completer, stored as the completer attribute.
- DeduplicateCompleter yields the wrapped completer's Completion objects unchanged, in their original order. It creates no new Completion objects.
- Applied text of a completion, as pseudocode:
  applied = text[0 : cursor + start_position] + completion.text + text[cursor : ]
  where text is document.text and cursor is document.cursor_position. The suffix always starts at cursor, never at cursor + start_position; use a separate boundary for each slice.
- Two completions are duplicates when their applied texts are equal. Only the first completion of each duplicate group is yielded.
- A completion whose applied text equals the unchanged document.text is dropped.
- DeduplicateCompleter overrides only get_completions. get_completions_async is inherited from Completer and drives it.
- merge_completers takes completers, then deduplicate: a bool with default False. deduplicate is a positional-or-keyword parameter; it is not keyword-only, so callers may pass it positionally.
- The merge_completers return annotation changes from _MergedCompleter to Completer.
- With deduplicate False, merge_completers returns the same _MergedCompleter as before. With True, it returns a DeduplicateCompleter wrapping a _MergedCompleter of the same completers.

## Workflows
1. Each DeduplicateCompleter.get_completions call starts with a new empty set of applied texts.
2. For each completion, compute the applied text, then drop it if it equals document.text, then drop it if it is already in the set. The no-op check happens first.
3. ConditionalCompleter evaluates its filter when iteration begins, not at construction.
4. Example with document text "he" and cursor at the end: Completion("hello", start -2) and Completion("llo", start 0) share applied text "hello", so only the first is yielded. Completion("he", start -2) has applied text "he", equal to the document text, so it is dropped.

## Implementation constraints
- Deduplicate by applied-text strings only. Do not hash or compare Completion objects: their display is a formatted-text list, so hash() raises TypeError. Do not dedup by completion.text alone.
- The duplicate set holds only str values, typed as a set of str.
- Use the existing to_filter helper and the FilterOrBool type from prompt_toolkit.filters. Use only typing and existing prompt_toolkit modules; add no third-party dependency.
- Do not change Completion, its equality or hash, or _MergedCompleter.
- Format with Black, line length 88.

## Module architecture
- New file completion/deduplicate.py contains DeduplicateCompleter. Its __all__ lists only "DeduplicateCompleter".
- deduplicate.py imports Iterable and Set from typing, Document from prompt_toolkit.document, and CompleteEvent, Completer, Completion from .base.
- completion/base.py: place ConditionalCompleter between DynamicCompleter and _MergedCompleter.
- completion/base.py: import FilterOrBool and to_filter from prompt_toolkit.filters, between the eventloop and formatted_text imports.
- completion/base.py __all__: add "ConditionalCompleter" after "CompleteEvent". Do not add DeduplicateCompleter there.
- merge_completers imports DeduplicateCompleter from .deduplicate inside the deduplicate branch only; a module-level import creates a cycle.
- completion/__init__.py: add ConditionalCompleter to the .base import list in alphabetical order. Import DeduplicateCompleter from .deduplicate between the .base and .filesystem imports.
- completion/__init__.py __all__: add "ConditionalCompleter" after "CompleteEvent", and a "# Deduplicate" group holding "DeduplicateCompleter" after the WordCompleter group.

## Documentation
- DeduplicateCompleter class docstring: removes duplicates, keeps only the first unique completions, and defines duplicates by equal resulting document text.
- ConditionalCompleter class docstring: enables or disables the wrapped completer's completions based on a condition; documents completer and filter (a Filter instance).
- merge_completers docstring: add a deduplicate parameter entry stating that True wraps the result in a DeduplicateCompleter.

## Test requirements
- Add test_deduplicate_completer to tests/test_completion.py after test_nested_completer. Do not modify existing tests.
- The test merges WordCompleter(["hello", "world", "abc", "def"]) with WordCompleter(["xyz", "xyz", "abc", "def"]) via merge_completers, using Document("") and CompleteEvent().
- With deduplicate False the test expects 8 completions; with deduplicate True it expects 5.
