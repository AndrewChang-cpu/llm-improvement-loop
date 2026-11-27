# Deduplicating completer and conditional completer for prompt_toolkit completion

## API contracts
- ConditionalCompleter is a Completer subclass in completion/base.py. Its constructor takes completer (a Completer), then filter (FilterOrBool), in that order.
- The constructor stores to_filter(filter) as its filter attribute. A value that is neither a bool nor a Filter raises TypeError from to_filter.
- ConditionalCompleter repr is the literal format "ConditionalCompleter(%r, filter=%r)" applied to the wrapped completer and the stored filter.
- ConditionalCompleter.get_completions yields the wrapped completer's completions unchanged when the filter is true. Otherwise it yields nothing and never calls the wrapped completer.
- ConditionalCompleter.get_completions_async follows the same rule, using the wrapped completer's get_completions_async.
- DeduplicateCompleter is a Completer subclass in completion/deduplicate.py. Its constructor takes one parameter, completer, stored as the completer attribute.
- DeduplicateCompleter yields the wrapped completer's Completion objects unchanged, in their original order. It creates no new Completion objects.
- Applied text of a completion: document text before position cursor_position + start_position, then completion.text, then document text from cursor_position onward.
- Two completions are duplicates when their applied texts are equal. Only the first of each duplicate group is yielded.
- A completion whose applied text equals the unchanged document text is dropped.
- DeduplicateCompleter overrides only get_completions. get_completions_async is inherited from Completer and drives it.
- merge_completers takes completers, then a keyword parameter named deduplicate, type bool, default False.
- The merge_completers return annotation becomes Completer (was _MergedCompleter). With deduplicate False it returns the same _MergedCompleter as before.
- With deduplicate True, merge_completers returns a DeduplicateCompleter wrapping a _MergedCompleter of the same completers.

## Workflows
1. Each DeduplicateCompleter.get_completions call starts with a new empty set of applied-text strings.
2. For each completion, check the no-op rule against the document text first, then the duplicate check against the set.
3. ConditionalCompleter evaluates its filter when iteration begins, not at construction.

## Implementation constraints
- Do not hash or compare Completion objects. Their display is a formatted-text list, so hash() raises TypeError.
- The duplicate set holds only applied-text strings, typed as a set of str.
- Do not dedup by Completion equality or by completion.text alone; use the applied text.
- Use the existing to_filter helper and FilterOrBool type from prompt_toolkit.filters.
- Use only typing and existing prompt_toolkit modules; add no third-party dependency.
- Do not change Completion, its equality or hash, or _MergedCompleter.
- Format with Black style, line length 88.

## Module architecture
- New file completion/deduplicate.py holds DeduplicateCompleter. Its __all__ lists only "DeduplicateCompleter".
- deduplicate.py imports Iterable and Set from typing, Document from prompt_toolkit.document, and CompleteEvent, Completer, Completion from .base.
- Place ConditionalCompleter in completion/base.py between DynamicCompleter and _MergedCompleter.
- completion/base.py imports FilterOrBool and to_filter from prompt_toolkit.filters, between the eventloop and formatted_text imports.
- Add "ConditionalCompleter" to completion/base.py __all__ after "CompleteEvent". Do not add DeduplicateCompleter there.
- In merge_completers, import DeduplicateCompleter from .deduplicate inside the deduplicate branch only; a module-level import creates a cycle.
- completion/__init__.py imports ConditionalCompleter in its .base import list, in alphabetical order, and imports DeduplicateCompleter from .deduplicate between the .base and .filesystem imports.
- completion/__init__.py __all__: add "ConditionalCompleter" after "CompleteEvent", and a "# Deduplicate" group holding "DeduplicateCompleter" after the WordCompleter group.

## Documentation
- DeduplicateCompleter class docstring: removes duplicates, keeps only the first unique completions, and defines duplicates by equal resulting document text.
- ConditionalCompleter class docstring: enables or disables the wrapped completer's completions based on a condition; documents completer and filter (a Filter instance).
- merge_completers docstring: add a deduplicate parameter entry stating that True wraps the result in a DeduplicateCompleter.

## Test requirements
- Add test_deduplicate_completer to tests/test_completion.py after test_nested_completer. Do not modify existing tests.
- The test merges WordCompleter(["hello", "world", "abc", "def"]) with WordCompleter(["xyz", "xyz", "abc", "def"]) via merge_completers, using Document("") and CompleteEvent().
- With deduplicate False the test expects 8 completions; with deduplicate True it expects 5.
