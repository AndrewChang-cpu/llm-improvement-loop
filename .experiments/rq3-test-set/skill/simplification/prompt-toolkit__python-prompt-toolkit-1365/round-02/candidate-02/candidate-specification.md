## API contracts
- ConditionalCompleter subclasses Completer. Its constructor takes completer and filter (FilterOrBool). Store completer and to_filter(filter) as the completer and filter attributes. Invalid types raise TypeError via to_filter.
- Repr: "ConditionalCompleter(%r, filter=%r)" over the completer and filter.
- get_completions and get_completions_async yield the wrapped completer's completions unchanged when the filter is true. Otherwise they yield nothing and do not call the wrapped completer. The async path iterates the wrapped get_completions_async.
- DeduplicateCompleter subclasses Completer and stores the wrapped completer as the completer attribute. It yields the wrapped Completion objects unchanged, in original order, creating none.
- Applied text (pseudocode, with text as document.text and cursor as document.cursor_position):
  applied = text[0 : cursor + start_position] + completion.text + text[cursor : ]
  The suffix always starts at cursor, not cursor + start_position.
- Completions are duplicates when their applied texts are equal; yield only the first of each group.
- DeduplicateCompleter overrides only get_completions; the inherited get_completions_async drives it.
- merge_completers takes completers, then deduplicate: a positional-or-keyword bool defaulting to False. Its return annotation becomes Completer.
- With deduplicate False it returns _MergedCompleter as before. With True it returns a DeduplicateCompleter wrapping a _MergedCompleter of the same completers.

## Workflows
1. Each get_completions call starts with an empty set of applied texts. For each completion, drop it if its applied text equals document.text; otherwise drop it if already seen.
2. ConditionalCompleter evaluates its filter when iteration begins, not at construction.
3. Example: text "he", cursor at end. Completion("hello", -2) and Completion("llo", 0) both apply to "hello"; yield only the first. Completion("he", -2) is dropped.

## Implementation constraints
- Deduplicate by applied-text strings only, never by Completion objects (hash() raises TypeError on their formatted-text display) or by completion.text alone.
- Use to_filter and FilterOrBool from prompt_toolkit.filters; import only typing and existing prompt_toolkit modules.
- Do not change Completion, its equality or hash, or _MergedCompleter.
- Format with Black, line length 88.

## Module architecture
- New file completion/deduplicate.py holds DeduplicateCompleter; __all__ lists only that name. Imports: Iterable and Set from typing, Document from prompt_toolkit.document, and CompleteEvent, Completer, Completion from .base.
- completion/base.py: place ConditionalCompleter between DynamicCompleter and _MergedCompleter, importing FilterOrBool and to_filter from prompt_toolkit.filters. Add "ConditionalCompleter" to __all__ after "CompleteEvent"; do not add DeduplicateCompleter.
- merge_completers imports DeduplicateCompleter lazily, in the deduplicate branch, to avoid an import cycle.
- completion/__init__.py: import ConditionalCompleter with the .base names alphabetically, and DeduplicateCompleter from .deduplicate between .base and .filesystem. In __all__, add "ConditionalCompleter" after "CompleteEvent" and a "# Deduplicate" group with "DeduplicateCompleter" after the WordCompleter group.

## Documentation
- DeduplicateCompleter: removes completions with equal resulting document text, keeping the first.
- ConditionalCompleter: enables or disables the wrapped completer by filter; documents completer and filter.
- merge_completers: add a deduplicate entry stating True wraps the result in a DeduplicateCompleter.

## Test requirements
- Add test_deduplicate_completer to tests/test_completion.py after test_nested_completer, leaving existing tests unchanged.
- Merge WordCompleter(["hello", "world", "abc", "def"]) with WordCompleter(["xyz", "xyz", "abc", "def"]) via merge_completers, using Document("") and CompleteEvent().
- Expect 8 completions with deduplicate False and 5 with True.
