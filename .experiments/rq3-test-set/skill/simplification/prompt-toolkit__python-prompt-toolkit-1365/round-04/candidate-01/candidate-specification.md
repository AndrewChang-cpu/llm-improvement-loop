## API contracts
- ConditionalCompleter subclasses Completer, takes completer and filter (FilterOrBool), and stores the completer and to_filter(filter). Invalid filters raise TypeError via to_filter.
- Its repr is "ConditionalCompleter(%r, filter=%r)".
- get_completions and get_completions_async yield wrapped completions unchanged when the filter is true; otherwise they yield nothing and never call the wrapped completer. The async path calls the wrapped get_completions_async.
- DeduplicateCompleter subclasses Completer, takes completer, and stores it as the completer attribute. It yields the wrapped Completion objects unchanged, in original order, creating none.
- Applied text (pseudocode; text is document.text, cursor is document.cursor_position):
  applied = text[0 : cursor + start_position] + completion.text + text[cursor : ]
- DeduplicateCompleter overrides only get_completions; get_completions_async is inherited.
- merge_completers takes completers, then deduplicate, a positional-or-keyword bool defaulting to False. Its return annotation becomes Completer. False returns _MergedCompleter as before; True returns a DeduplicateCompleter wrapping a _MergedCompleter of the same completers.

## Workflows
1. Each get_completions call starts with an empty set of applied texts. Drop a completion if its applied text equals document.text or was already seen; otherwise yield it.
2. ConditionalCompleter evaluates its filter when iteration begins, not at construction.

## Implementation constraints
- Deduplicate by applied-text strings only, never by Completion objects (unhashable, since display is formatted text) or completion.text alone.
- Use only the existing to_filter helper, FilterOrBool, typing, and prompt_toolkit modules.
- Do not change Completion, its equality or hash, or _MergedCompleter.
- Format with Black, line length 88.

## Module architecture
- New completion/deduplicate.py defines DeduplicateCompleter alone in __all__, importing Iterable, Set, Document, CompleteEvent, Completer, and Completion.
- completion/base.py: place ConditionalCompleter between DynamicCompleter and _MergedCompleter, importing FilterOrBool and to_filter. Add it to __all__ after "CompleteEvent"; do not export DeduplicateCompleter there.
- merge_completers imports DeduplicateCompleter inside the deduplicate branch only, avoiding an import cycle.
- completion/__init__.py exports both new classes, adding them to __all__ after "CompleteEvent" and the WordCompleter group.

## Documentation
- Document DeduplicateCompleter, ConditionalCompleter, and the merge_completers deduplicate option (True wraps the result in a DeduplicateCompleter).

## Test requirements
- Add test_deduplicate_completer to tests/test_completion.py after test_nested_completer, leaving existing tests unchanged.
- Merge a WordCompleter of hello, world, abc, def with one of xyz, xyz, abc, def via merge_completers, using an empty Document and default CompleteEvent.
- Expect 8 completions with deduplicate False and 5 with True.
