## API contracts
- ConditionalCompleter subclasses Completer, takes completer and filter (FilterOrBool), and stores the completer and to_filter(filter). Invalid filters raise TypeError via to_filter.
- Its repr is "ConditionalCompleter(%r, filter=%r)".
- When the filter is true, get_completions and get_completions_async yield the wrapped completions unchanged; otherwise they yield nothing and never call the wrapped completer. The async path delegates to the wrapped get_completions_async.
- DeduplicateCompleter subclasses Completer, overrides only get_completions, and stores the wrapped completer as the completer attribute. It yields the wrapped Completion objects unchanged, in order, creating none.
- Applied text (pseudocode; text is document.text, cursor is document.cursor_position):
  applied = text[0 : cursor + start_position] + completion.text + text[cursor : ]
- Yield only the first of each group of equal applied texts.
- merge_completers takes completers, then deduplicate, a positional-or-keyword bool defaulting to False. Return annotation: Completer. False returns _MergedCompleter as before. True returns a DeduplicateCompleter wrapping a _MergedCompleter of the same completers.

## Workflows
1. Each get_completions call starts with an empty set of applied texts. Drop a completion whose applied text equals document.text or was already seen.
2. ConditionalCompleter evaluates its filter when iteration begins, not at construction.

## Implementation constraints
- Deduplicate by applied-text strings only, never by Completion objects (unhashable) or completion.text alone.
- Use only to_filter, FilterOrBool, typing, and existing prompt_toolkit modules.
- Do not change Completion, its equality or hash, or _MergedCompleter.
- Format with Black, line length 88.

## Module architecture
- New completion/deduplicate.py defines DeduplicateCompleter alone in __all__. It imports Iterable and Set from typing, Document, and Completer, Completion, CompleteEvent from .base.
- completion/base.py: place ConditionalCompleter between DynamicCompleter and _MergedCompleter, importing FilterOrBool and to_filter. Add it to __all__ after "CompleteEvent". Do not export DeduplicateCompleter there.
- merge_completers imports DeduplicateCompleter inside its deduplicate branch to avoid an import cycle.
- completion/__init__.py exports both classes in __all__, after "CompleteEvent" and the WordCompleter group.

## Documentation
- Document DeduplicateCompleter (removes duplicate completions), ConditionalCompleter (enables or disables by filter), and merge_completers' deduplicate option (True adds deduplication).

## Test requirements
- Add test_deduplicate_completer after test_nested_completer in tests/test_completion.py without changing existing tests.
- Merge a WordCompleter of hello, world, abc, def with one of xyz, xyz, abc, def via merge_completers, using an empty Document and a default CompleteEvent.
- Expect 8 completions with deduplicate False and 5 with True.
