# Deduplicating and conditional completers for prompt_toolkit

## API contracts
- ConditionalCompleter subclasses Completer. Its constructor takes completer (a Completer), then filter (FilterOrBool). It stores completer as the completer attribute and to_filter(filter) as the filter attribute. to_filter raises TypeError for values that are neither bool nor Filter.
- Its repr is "ConditionalCompleter(%r, filter=%r)" with the wrapped completer and stored filter.
- get_completions yields the wrapped completer's completions unchanged when the stored filter is true. Otherwise it yields nothing and never calls the wrapped completer. get_completions_async follows the same rule using the wrapped get_completions_async.
- DeduplicateCompleter subclasses Completer. Its constructor takes one parameter, completer, stored as the completer attribute.
- It yields the wrapped completer's Completion objects unchanged, in original order, creating no new ones.
- Applied text, as pseudocode:
  applied = text[0 : cursor + start_position] + completion.text + text[cursor : ]
  where text is document.text and cursor is document.cursor_position. The suffix starts at cursor, not cursor + start_position.
- Completions are duplicates when their applied texts are equal. Only the first of each duplicate group is yielded.
- DeduplicateCompleter overrides only get_completions; get_completions_async is inherited from Completer and drives it.
- merge_completers takes completers, then deduplicate (bool, default False). deduplicate may be passed positionally. Its return annotation changes from _MergedCompleter to Completer.
- With deduplicate False, it returns the same _MergedCompleter as before. With True, it returns a DeduplicateCompleter wrapping a _MergedCompleter of the same completers.

## Workflows
1. Each get_completions call of DeduplicateCompleter starts with a new empty set of applied texts.
2. For each completion, compute its applied text. Drop it if it equals document.text (checked first), then drop it if already in the set.
3. ConditionalCompleter evaluates its filter when iteration begins, not at construction.
4. Example: document text "he", cursor at end. Completion("hello", start -2) and Completion("llo", start 0) share applied text "hello", so only the first is yielded. Completion("he", start -2) has applied text "he", equal to document.text, so it is dropped.

## Implementation constraints
- Deduplicate by applied-text strings only. Do not hash or compare Completion objects, since their display is a formatted-text list and hash() raises TypeError. Do not dedup by completion.text alone.
- The duplicate set is typed as set of str.
- Use only typing and existing prompt_toolkit modules, including to_filter and FilterOrBool from prompt_toolkit.filters. Add no third-party dependency.
- Do not change Completion, its equality or hash, or _MergedCompleter.
- Format with Black, line length 88.

## Module architecture
- completion/deduplicate.py is a new file; its __all__ lists only "DeduplicateCompleter".
- deduplicate.py imports Iterable and Set from typing, Document from prompt_toolkit.document, and CompleteEvent, Completer, Completion from .base.
- completion/base.py: place ConditionalCompleter between DynamicCompleter and _MergedCompleter. Import FilterOrBool and to_filter from prompt_toolkit.filters between the eventloop and formatted_text imports.
- completion/base.py __all__: add "ConditionalCompleter" after "CompleteEvent". Do not add DeduplicateCompleter there.
- merge_completers imports DeduplicateCompleter from .deduplicate inside the deduplicate branch only, since a module-level import creates a cycle.
- completion/__init__.py: add ConditionalCompleter to the .base import list alphabetically. Import DeduplicateCompleter from .deduplicate between the .base and .filesystem imports.
- completion/__init__.py __all__: add "ConditionalCompleter" after "CompleteEvent", and a "# Deduplicate" group with "DeduplicateCompleter" after the WordCompleter group.

## Documentation
- DeduplicateCompleter docstring: explains that duplicates have equal resulting document text.
- ConditionalCompleter docstring: documents completer and filter (a Filter instance).
- merge_completers docstring: add a deduplicate entry stating True wraps the result in a DeduplicateCompleter.

## Test requirements
- Add test_deduplicate_completer to tests/test_completion.py after test_nested_completer, leaving existing tests unchanged.
- Merge WordCompleter(["hello", "world", "abc", "def"]) with WordCompleter(["xyz", "xyz", "abc", "def"]) via merge_completers, using Document("") and CompleteEvent(). Expect 8 completions with deduplicate False and 5 with True.
