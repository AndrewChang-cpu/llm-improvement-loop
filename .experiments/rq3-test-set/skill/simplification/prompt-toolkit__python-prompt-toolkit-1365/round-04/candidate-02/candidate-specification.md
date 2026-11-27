## API contracts
- ConditionalCompleter subclasses Completer, taking completer and filter (FilterOrBool), and stores completer and to_filter(filter).
- Its repr is "ConditionalCompleter(%r, filter=%r)".
- Both get_completions and get_completions_async yield the wrapped completions unchanged when the filter is true. Otherwise they yield nothing without calling the wrapped completer. The async method delegates to the wrapped get_completions_async.
- DeduplicateCompleter subclasses Completer and stores completer as attribute completer. It yields the wrapped Completion objects unchanged.
- Applied text (pseudocode; text is document.text, cursor is document.cursor_position):
  applied = text[0 : cursor + start_position] + completion.text + text[cursor : ]
- Duplicates are completions with equal applied text. Yield only the first of each group, and drop any completion whose applied text equals document.text.
- DeduplicateCompleter overrides only get_completions; get_completions_async is inherited.
- merge_completers takes completers and positional-or-keyword deduplicate (default False) and returns Completer. False returns _MergedCompleter; True wraps the merged completer in DeduplicateCompleter.

## Workflows
1. Each get_completions call starts with no applied texts seen.
2. ConditionalCompleter evaluates its filter when iteration begins, not at construction.

## Implementation constraints
- Deduplicate by applied-text strings only, never by Completion objects (unhashable, since display is formatted text) or by completion.text alone.
- Use only to_filter, FilterOrBool, typing, and existing prompt_toolkit modules.
- Do not change Completion, its equality or hash, or _MergedCompleter.
- Format with Black, line length 88.

## Module architecture
- New completion/deduplicate.py defines DeduplicateCompleter alone in __all__. Import Iterable and Set from typing, Document from prompt_toolkit.document, and CompleteEvent, Completer, Completion from .base.
- completion/base.py: place ConditionalCompleter between DynamicCompleter and _MergedCompleter, importing FilterOrBool and to_filter; add ConditionalCompleter to __all__ but not DeduplicateCompleter.
- merge_completers imports DeduplicateCompleter inside the deduplicate branch only, avoiding an import cycle.
- completion/__init__.py exports both classes in __all__.

## Documentation
- Docstrings: DeduplicateCompleter keeps the first of each duplicate group; ConditionalCompleter enables or disables its completer by filter; merge_completers' deduplicate option wraps the result in DeduplicateCompleter when True.

## Test requirements
- Add test_deduplicate_completer after test_nested_completer in tests/test_completion.py, leaving existing tests unchanged.
- It merges a WordCompleter of hello, world, abc, def with one of xyz, xyz, abc, def via merge_completers, using an empty Document and default CompleteEvent, expecting 8 completions with deduplicate False and 5 with True.
