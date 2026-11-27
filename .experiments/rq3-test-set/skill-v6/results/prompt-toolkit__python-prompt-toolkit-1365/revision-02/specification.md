Deduplicating and conditional completer wrappers for prompt_toolkit completion.

## API contracts
- `DeduplicateCompleter`: subclass of `Completer`; constructor parameter `completer`, stored as `self.completer`.
- `DeduplicateCompleter` overrides only `get_completions`, yielding `Completion` objects; the async path is inherited from `Completer`.
- Duplicate key is the text the document would contain after applying the completion.
- Pseudocode: text_if_applied = before + completion.text + after; before = document.text up to cursor_position + start_position; after = document.text from cursor_position.
- Per completion, in order: skip if text_if_applied equals document.text; else skip if already seen; else record and yield.
- The seen-set holds text_if_applied strings only. Never store or hash `Completion` objects: `Completion.__hash__` raises TypeError because `display` is a list.
- `ConditionalCompleter`: subclass of `Completer`; constructor parameters `completer` and `filter` (FilterOrBool); stores `self.completer`, and stores `self.filter` as the result of `to_filter(filter)`.
- `ConditionalCompleter.get_completions` and `get_completions_async`: evaluate the filter when iteration starts; if true, yield each completion of the wrapped completer's same method; otherwise yield nothing.
- `ConditionalCompleter.__repr__`: "ConditionalCompleter(%r, filter=%r)" with the wrapped completer and the filter.
- `merge_completers`: parameters `completers` (Sequence of Completer) and `deduplicate` (bool, default False); return annotation `Completer`.
- `deduplicate=False`: returns an unwrapped `_MergedCompleter` over `completers`, unchanged.
- `deduplicate=True`: returns a `DeduplicateCompleter` wrapping a `_MergedCompleter` over `completers`; deduplication spans all sub-completers.

## Implementation constraints
- Do not change `Completion`, its `__eq__` or `__hash__`, or any existing class.
- In base.py, import `FilterOrBool` and `to_filter` from `prompt_toolkit.filters`, between the `eventloop` and `formatted_text` imports.
- In `merge_completers`, import `DeduplicateCompleter` inside the `deduplicate` branch only, not at module top.
- Reuse `_MergedCompleter`; add no parallel merging path.

## Module architecture
- New `prompt_toolkit/completion/deduplicate.py`: `__all__` lists only "DeduplicateCompleter"; imports `Iterable` and `Set` from typing, `Document`, and `CompleteEvent`, `Completer`, `Completion` from `.base`.
- base.py: add `ConditionalCompleter` after `DynamicCompleter`, before `_MergedCompleter`.
- base.py `__all__`: add "ConditionalCompleter" after "CompleteEvent"; do not list DeduplicateCompleter.
- `prompt_toolkit/completion/__init__.py`: add `ConditionalCompleter` to the `.base` import list after `Completion`; import `DeduplicateCompleter` from `.deduplicate` between the `.base` and `.filesystem` imports.
- `__init__.py` `__all__`: add "ConditionalCompleter" after "CompleteEvent"; append a "# Deduplicate" comment and "DeduplicateCompleter" at the end.

## Documentation
- `DeduplicateCompleter` docstring: wrapper that removes duplicates, keeping only the first unique completions; duplicates give the same document text when applied.
- `ConditionalCompleter` docstring: enables or disables the wrapped completer depending on the filter; `:param completer:` and `:param filter:`.
- `merge_completers` docstring: keep the summary; add `:param deduplicate:`, stating that True wraps the result in `DeduplicateCompleter`.

## Test requirements
- Add `test_deduplicate_completer` at the end of tests/test_completion.py. Change no existing test function.
- Add `DeduplicateCompleter` and `merge_completers` to the existing top-level `from prompt_toolkit.completion import (...)` list: DeduplicateCompleter after CompleteEvent, merge_completers after WordCompleter. No function-local import.
- Call `merge_completers` on `WordCompleter(["hello", "world", "abc", "def"])` and `WordCompleter(["xyz", "xyz", "abc", "def"])`, passing `deduplicate` as a keyword argument, with an empty `Document` and `CompleteEvent()`.
- Assert 8 completions for `deduplicate=False`, and 5 for `deduplicate=True`.
