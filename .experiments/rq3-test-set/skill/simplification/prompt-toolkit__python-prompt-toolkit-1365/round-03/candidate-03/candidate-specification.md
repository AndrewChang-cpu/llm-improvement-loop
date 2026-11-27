## API contracts
- ConditionalCompleter subclasses Completer, taking completer and filter (FilterOrBool), stored as completer and to_filter(filter); invalid filters raise TypeError.
- Its repr is "ConditionalCompleter(%r, filter=%r)" with the completer and filter.
- get_completions and get_completions_async yield wrapped completions unchanged when the filter is true; otherwise they yield nothing without calling the wrapped completer. The async path iterates the wrapped get_completions_async.
- DeduplicateCompleter subclasses Completer, takes completer, and stores it as the completer attribute. It yields wrapped completions unchanged, in order, creating none.
- Applied text (pseudocode; text is document.text, cursor is document.cursor_position):
  applied = text[0 : cursor + start_position] + completion.text + text[cursor : ]
- Duplicates share an applied text; yield only the first of each group. Drop any completion whose applied text equals document.text.
- DeduplicateCompleter overrides only get_completions; get_completions_async is inherited.
- merge_completers takes completers, then deduplicate (positional-or-keyword bool, default False); its return annotation becomes Completer.
- With True, it wraps a _MergedCompleter of the same completers in a DeduplicateCompleter; with False, it returns _MergedCompleter.

## Workflows
1. Each get_completions call starts with an empty set of applied texts.
2. For each completion, drop it if its applied text equals document.text or was already seen.
3. ConditionalCompleter evaluates its filter when iteration begins, not at construction.
4. Example: text "he", cursor at end. Completion("hello", -2) and Completion("llo", 0) both apply to "hello"; yield only the first.

## Implementation constraints
- Deduplicate by applied-text strings only: Completion objects are unhashable, and completion.text alone is insufficient.
- Use only existing to_filter, FilterOrBool, typing, and prompt_toolkit modules.
- Leave Completion, its equality and hash, and _MergedCompleter unchanged.
- Format with Black, line length 88.

## Module architecture
- New file completion/deduplicate.py defines DeduplicateCompleter, alone in __all__, importing Iterable and Set from typing, Document from prompt_toolkit.document, and CompleteEvent, Completer, Completion from .base.
- completion/base.py: place ConditionalCompleter between DynamicCompleter and _MergedCompleter, importing FilterOrBool and to_filter from prompt_toolkit.filters; add it to __all__ after "CompleteEvent"; do not add DeduplicateCompleter.
- merge_completers imports DeduplicateCompleter only inside the deduplicate branch; a module-level import would create a cycle.
- completion/__init__.py: export both classes; add ConditionalCompleter to __all__ after "CompleteEvent" and DeduplicateCompleter after the WordCompleter group.

## Documentation
- Docstrings describe DeduplicateCompleter's behavior, ConditionalCompleter's completer and filter, and merge_completers' deduplicate option.

## Test requirements
- Add test_deduplicate_completer to tests/test_completion.py after test_nested_completer without modifying existing tests.
- Merge a WordCompleter of hello, world, abc, def with one of xyz, xyz, abc, def via merge_completers, using an empty Document and default CompleteEvent.
- Expect 8 completions with deduplicate False and 5 with True.
