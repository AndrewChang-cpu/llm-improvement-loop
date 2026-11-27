## API contracts
- ConditionalCompleter subclasses Completer. Its constructor takes completer and filter (FilterOrBool), stores completer, and stores to_filter(filter). Invalid filter values raise TypeError.
- Its repr is "ConditionalCompleter(%r, filter=%r)".
- get_completions and get_completions_async yield the wrapped completions unchanged when the filter is true. Otherwise they yield nothing without calling the wrapped completer. The async path iterates the wrapped get_completions_async.
- DeduplicateCompleter subclasses Completer, takes completer, and stores it as the completer attribute. It yields the wrapped Completion objects unchanged, in original order, creating none.
- Applied text (pseudocode; text is document.text, cursor is document.cursor_position):
  applied = text[0 : cursor + start_position] + completion.text + text[cursor : ]
- DeduplicateCompleter overrides only get_completions; get_completions_async is inherited.
- merge_completers takes completers, then deduplicate: a positional-or-keyword bool defaulting to False. Its return annotation becomes Completer. With False it returns _MergedCompleter as before. With True it wraps a _MergedCompleter of the same completers in a DeduplicateCompleter.

## Workflows
1. Each get_completions call starts with an empty set of applied texts.
2. For each completion, compute its applied text. Drop it if it equals document.text. Otherwise yield it only if its applied text was not already seen.
3. ConditionalCompleter evaluates its filter when iteration begins, not at construction.
4. Example: text "he", cursor at end. Completion("hello", -2) and Completion("llo", 0) both apply to "hello"; yield only the first.

## Implementation constraints
- Deduplicate by applied-text strings only, never by Completion objects (unhashable, since display is formatted text) or by completion.text alone.
- Use only the existing to_filter helper, FilterOrBool, typing, and existing prompt_toolkit modules.
- Do not change Completion, its equality or hash, or _MergedCompleter.
- Format with Black, line length 88.

## Module architecture
- New file completion/deduplicate.py defines DeduplicateCompleter, listed alone in __all__. Import Iterable and Set from typing, Document from prompt_toolkit.document, and CompleteEvent, Completer, Completion from .base.
- completion/base.py: place ConditionalCompleter between DynamicCompleter and _MergedCompleter, importing FilterOrBool and to_filter from prompt_toolkit.filters. Add it to __all__ after "CompleteEvent". Do not export DeduplicateCompleter there.
- merge_completers imports DeduplicateCompleter inside the deduplicate branch only, because a module-level import creates a cycle.
- completion/__init__.py: export both classes. Add ConditionalCompleter to __all__ after "CompleteEvent" and DeduplicateCompleter after the WordCompleter group.

## Documentation
- Docstrings for DeduplicateCompleter and ConditionalCompleter, and a deduplicate entry for merge_completers. Describe keeping the first duplicate, and enabling or disabling completions by filter.

## Test requirements
- Add test_deduplicate_completer to tests/test_completion.py after test_nested_completer. Do not modify existing tests.
- Merge a WordCompleter of hello, world, abc, def with one of xyz, xyz, abc, def via merge_completers, using an empty Document and a default CompleteEvent.
- Expect 8 completions with deduplicate False and 5 with True.
