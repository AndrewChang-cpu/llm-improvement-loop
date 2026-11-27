## API contracts
- ConditionalCompleter subclasses Completer. It takes completer, then filter (FilterOrBool), storing completer and to_filter(filter). Invalid filter values raise TypeError via to_filter.
- Its repr is "ConditionalCompleter(%r, filter=%r)" with the completer and filter.
- get_completions and get_completions_async yield the wrapped completions unchanged when the filter is true. Otherwise they yield nothing and never call the wrapped completer. The async path iterates the wrapped get_completions_async.
- DeduplicateCompleter subclasses Completer, takes completer, and stores it as the completer attribute. It yields the wrapped Completion objects unchanged, in original order, creating none.
- Applied text (pseudocode; text is document.text, cursor is document.cursor_position):
  applied = text[0 : cursor + start_position] + completion.text + text[cursor : ]
  The suffix always starts at cursor.
- Completions are duplicates when applied texts are equal; yield only the first of each group. Drop any completion whose applied text equals document.text.
- DeduplicateCompleter overrides only get_completions; get_completions_async is inherited.
- merge_completers takes completers, then deduplicate: a positional-or-keyword bool defaulting to False. Its return annotation becomes Completer.
- With deduplicate False, it returns _MergedCompleter as before. With True, it returns a DeduplicateCompleter wrapping a _MergedCompleter of the same completers.

## Workflows
1. Each get_completions call starts with an empty set of applied texts.
2. For each completion, compute its applied text. Drop it if it equals document.text; otherwise drop it if already seen.
3. ConditionalCompleter evaluates its filter when iteration begins, not at construction.
4. Example: text "he", cursor at end. Completion("hello", -2) and Completion("llo", 0) both apply to "hello"; yield only the first.

## Implementation constraints
- Deduplicate by applied-text strings only, never by Completion objects (unhashable, since their display is formatted text) or by completion.text alone.
- Use the existing to_filter helper and FilterOrBool, plus typing and existing prompt_toolkit modules only.
- Do not change Completion, its equality or hash, or _MergedCompleter.
- Format with Black, line length 88.

## Module architecture
- New file completion/deduplicate.py defines DeduplicateCompleter, listed alone in __all__. Import Iterable and Set from typing, Document from prompt_toolkit.document, and CompleteEvent, Completer, Completion from .base.
- completion/base.py: place ConditionalCompleter between DynamicCompleter and _MergedCompleter, importing FilterOrBool and to_filter from prompt_toolkit.filters. Add it to __all__ after "CompleteEvent". Do not export DeduplicateCompleter there.
- merge_completers imports DeduplicateCompleter inside the deduplicate branch only, because a module-level import creates a cycle.
- completion/__init__.py: export ConditionalCompleter and DeduplicateCompleter, adding both to __all__ after "CompleteEvent" and after the WordCompleter group respectively.

## Documentation
- DeduplicateCompleter: removes completions whose resulting document text duplicates an earlier one, keeping the first.
- ConditionalCompleter: enables or disables the wrapped completer's completions based on a condition; documents completer and filter.
- merge_completers: add a deduplicate entry stating True wraps the result in a DeduplicateCompleter.

## Test requirements
- Add test_deduplicate_completer to tests/test_completion.py after test_nested_completer. Do not modify existing tests.
- Merge a WordCompleter of hello, world, abc, def with one of xyz, xyz, abc, def via merge_completers, using an empty Document and a default CompleteEvent.
- Expect 8 completions with deduplicate False and 5 with True.
