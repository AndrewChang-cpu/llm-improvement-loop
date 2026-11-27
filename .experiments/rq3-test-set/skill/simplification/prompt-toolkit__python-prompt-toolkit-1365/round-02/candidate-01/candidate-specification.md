## API contracts
- ConditionalCompleter subclasses Completer. Its constructor takes completer, then filter (FilterOrBool), and stores completer and to_filter(filter) as attributes of those names. Non-bool, non-Filter values raise TypeError via to_filter.
- Repr is "ConditionalCompleter(%r, filter=%r)" with completer and filter.
- get_completions and get_completions_async yield the wrapped completions unchanged when the filter is true. Otherwise they yield nothing without calling the wrapped completer. The async path iterates the wrapped get_completions_async.
- DeduplicateCompleter subclasses Completer, takes completer, and stores it as attribute completer. It yields the wrapped Completion objects unchanged, in original order, creating none.
- Applied text (pseudocode; text is document.text, cursor is document.cursor_position):
  applied = text[0 : cursor + start_position] + completion.text + text[cursor : ]
  The suffix always starts at cursor, not cursor + start_position.
- Completions are duplicates when applied texts are equal. Yield only the first of each group. Drop a completion whose applied text equals document.text.
- DeduplicateCompleter overrides only get_completions.
- merge_completers takes completers, then deduplicate: a bool defaulting to False, positional-or-keyword. Its return annotation changes from _MergedCompleter to Completer.
- Deduplicate False returns _MergedCompleter as before. True returns a DeduplicateCompleter wrapping a _MergedCompleter of the same completers.

## Workflows
1. Each get_completions call starts with an empty set of applied texts.
2. For each completion, compute applied text. Drop it if it equals document.text (checked first); otherwise drop it if already seen.
3. ConditionalCompleter evaluates its filter when iteration begins, not at construction.
4. Example: text "he", cursor at end. Completion("hello", -2) and Completion("llo", 0) both apply to "hello"; yield only the first. Completion("he", -2) is dropped.

## Implementation constraints
- Deduplicate by applied-text strings in a set of str. Never use Completion objects (hash() raises TypeError) or completion.text alone.
- Use the existing to_filter helper and FilterOrBool from prompt_toolkit.filters, plus typing and existing prompt_toolkit modules only.
- Do not change Completion, its equality or hash, or _MergedCompleter.
- Format with Black, line length 88.

## Module architecture
- New file completion/deduplicate.py holds DeduplicateCompleter; __all__ lists only that name. Imports: Iterable and Set from typing, Document from prompt_toolkit.document, and CompleteEvent, Completer, Completion from .base.
- completion/base.py: place ConditionalCompleter between DynamicCompleter and _MergedCompleter, importing FilterOrBool and to_filter from prompt_toolkit.filters. Add "ConditionalCompleter" to __all__ after "CompleteEvent". Do not export DeduplicateCompleter there.
- merge_completers imports DeduplicateCompleter inside the deduplicate branch only, since a module-level import creates a cycle.
- completion/__init__.py: export ConditionalCompleter in the .base imports and __all__ (after CompleteEvent). Import DeduplicateCompleter from .deduplicate, and add a "# Deduplicate" __all__ group after WordCompleter.

## Documentation
- DeduplicateCompleter: removes duplicates, keeping the first unique completions; duplicates have equal resulting document text.
- ConditionalCompleter: enables or disables the wrapped completer based on a condition; documents completer and filter.
- merge_completers: add a deduplicate entry stating True wraps the result in a DeduplicateCompleter.

## Test requirements
- Add test_deduplicate_completer to tests/test_completion.py after test_nested_completer. Do not modify existing tests.
- Merge WordCompleter(["hello", "world", "abc", "def"]) with WordCompleter(["xyz", "xyz", "abc", "def"]) via merge_completers, using Document("") and CompleteEvent().
- Expect 8 completions with deduplicate False and 5 with True.
