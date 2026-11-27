## API contracts
- ConditionalCompleter subclasses Completer. Its constructor takes completer, then filter (FilterOrBool). It stores completer and to_filter(filter) as the completer and filter attributes. Non-bool, non-Filter values raise TypeError via to_filter.
- ConditionalCompleter repr is "ConditionalCompleter(%r, filter=%r)", applied to the completer and filter.
- get_completions and get_completions_async yield the wrapped completer's completions unchanged when the filter is true. Otherwise they yield nothing and do not call the wrapped completer. The async path iterates the wrapped get_completions_async.
- DeduplicateCompleter subclasses Completer, takes completer, and stores it as the completer attribute. It yields the wrapped completer's unchanged Completion objects in original order, creating none.
- Applied text (pseudocode; text is document.text, cursor is document.cursor_position):
  applied = text[0 : cursor + start_position] + completion.text + text[cursor : ]
  The suffix always starts at cursor, not cursor + start_position.
- Completions are duplicates when their applied texts are equal. Yield only the first of each group. Drop a completion whose applied text equals document.text.
- DeduplicateCompleter overrides only get_completions; the inherited get_completions_async drives it.
- merge_completers takes completers, then deduplicate: a bool defaulting to False, positional-or-keyword. Its return annotation changes from _MergedCompleter to Completer.
- With deduplicate False, it returns _MergedCompleter as before. With True, it returns a DeduplicateCompleter wrapping a _MergedCompleter of the same completers.

## Workflows
1. Each get_completions call starts with an empty set of applied texts.
2. For each completion, compute applied text, drop it if it equals document.text (checked first), else drop it if already seen.
3. ConditionalCompleter evaluates its filter when iteration begins, not at construction.
4. Example, document text "he" with cursor at end: Completion("hello", -2) and Completion("llo", 0) both apply to "hello"; only the first is yielded. Completion("he", -2) applies to "he" and is dropped.

## Implementation constraints
- Deduplicate by applied-text strings only, never by Completion objects (their display is a formatted-text list, so hash() raises TypeError) or by completion.text alone.
- The duplicate set is a set of str.
- Use the existing to_filter helper and FilterOrBool from prompt_toolkit.filters; use only typing and existing prompt_toolkit modules, with no third-party dependency.
- Do not change Completion, its equality or hash, or _MergedCompleter.
- Format with Black, line length 88.

## Module architecture
- New file completion/deduplicate.py holds DeduplicateCompleter, with __all__ listing only that name. Its imports: Iterable and Set from typing, Document from prompt_toolkit.document, and CompleteEvent, Completer, Completion from .base.
- completion/base.py: place ConditionalCompleter between DynamicCompleter and _MergedCompleter. Import FilterOrBool and to_filter from prompt_toolkit.filters between the eventloop and formatted_text imports. Add "ConditionalCompleter" to __all__ after "CompleteEvent"; do not add DeduplicateCompleter.
- merge_completers imports DeduplicateCompleter from .deduplicate inside the deduplicate branch only, since a module-level import creates a cycle.
- completion/__init__.py: add ConditionalCompleter to the .base import list alphabetically, and import DeduplicateCompleter from .deduplicate between the .base and .filesystem imports. In __all__, add "ConditionalCompleter" after "CompleteEvent" and a "# Deduplicate" group with "DeduplicateCompleter" after the WordCompleter group.

## Documentation
- DeduplicateCompleter docstring: removes duplicates, keeping the first unique completions; duplicates have equal resulting document text.
- ConditionalCompleter docstring: enables or disables the wrapped completer's completions based on a condition; documents completer and filter (a Filter instance).
- merge_completers docstring: add a deduplicate entry stating True wraps the result in a DeduplicateCompleter.

## Test requirements
- Add test_deduplicate_completer to tests/test_completion.py after test_nested_completer. Do not modify existing tests.
- Merge WordCompleter(["hello", "world", "abc", "def"]) with WordCompleter(["xyz", "xyz", "abc", "def"]) via merge_completers, using Document("") and CompleteEvent().
- Expect 8 completions with deduplicate False and 5 with True.
