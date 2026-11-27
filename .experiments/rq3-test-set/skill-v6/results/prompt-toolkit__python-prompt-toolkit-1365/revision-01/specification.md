Deduplicating and conditional completer wrappers for prompt_toolkit completion.

## API contracts
- `DeduplicateCompleter`: subclass of `Completer`; constructor parameter `completer`, stored as `self.completer`.
- `DeduplicateCompleter` overrides only `get_completions`, which yields `Completion` objects. The async path is inherited from `Completer`.
- Duplicate key is the text the document would contain after applying the completion.
- Pseudocode: text_if_applied = before + completion.text + after; before = document.text up to cursor_position + start_position; after = document.text from cursor_position.
- Per completion, in order: if text_if_applied equals document.text, skip (no-op). Else, if already seen, skip. Else record and yield.
- The seen-set holds text_if_applied strings only. Never store, compare, or hash `Completion` objects: `Completion.__hash__` raises TypeError because `display` is an unhashable list.
- `ConditionalCompleter`: subclass of `Completer`; constructor parameters `completer` and `filter` (FilterOrBool); stores `self.completer` and `self.filter = to_filter(filter)`.
- `ConditionalCompleter.get_completions` and `get_completions_async`: evaluate `self.filter()` when iteration starts; if true, yield each completion from the wrapped completer's same method; else yield nothing.
- `ConditionalCompleter.__repr__`: "ConditionalCompleter(%r, filter=%r)" with the wrapped completer and the filter.
- `merge_completers`: parameters `completers` (Sequence of Completer) and `deduplicate` (bool, default False); return annotation `Completer`.
- `deduplicate=False`: returns `_MergedCompleter(completers)`, unchanged.
- `deduplicate=True`: returns `DeduplicateCompleter` wrapping `_MergedCompleter(completers)`; deduplication spans all sub-completers.

## Implementation constraints
- Do not change `Completion`, its `__eq__` or `__hash__`, or any existing class.
- Import `FilterOrBool` and `to_filter` from `prompt_toolkit.filters` in base.py, between the eventloop and formatted_text import lines.
- In `merge_completers`, import `DeduplicateCompleter` inside the function body, not at module top.
- Reuse `_MergedCompleter`; add no parallel merging path.

## Module architecture
- New file `prompt_toolkit/completion/deduplicate.py`: `__all__` = ["DeduplicateCompleter"]; imports `Iterable` and `Set` from typing, `Document`, and `CompleteEvent`, `Completer`, `Completion` from `.base`.
- base.py: add `ConditionalCompleter` after `DynamicCompleter`, before `_MergedCompleter`.
- base.py `__all__`: add "ConditionalCompleter" after "CompleteEvent" only; DeduplicateCompleter is not listed here.
- `prompt_toolkit/completion/__init__.py`: add `ConditionalCompleter` to the `.base` import list after `Completion`.
- `__init__.py`: add `from .deduplicate import DeduplicateCompleter` between the `.base` import block and the `.filesystem` import.
- `__init__.py` `__all__`: add "ConditionalCompleter" after "CompleteEvent"; append a "# Deduplicate" comment and "DeduplicateCompleter" at the end.

## Documentation
- `DeduplicateCompleter` docstring: removes duplicates, keeps first unique completions; duplicates give the same document text when applied; no-op completions are dropped.
- `ConditionalCompleter` docstring: enables or disables the wrapped completer depending on the filter; `:param completer:` and `:param filter:`.
- `merge_completers` docstring: keep the summary; add `:param deduplicate:`, True wraps the result in `DeduplicateCompleter`.

## Test requirements
- Add `test_deduplicate_completer` at the end of tests/test_completion.py. Do not change existing tests.
- Use `merge_completers` on `WordCompleter(["hello", "world", "abc", "def"])` and `WordCompleter(["xyz", "xyz", "abc", "def"])`, with an empty `Document` and `CompleteEvent()`.
- Assert 8 completions for `deduplicate=False`, and 5 for `deduplicate=True`.
