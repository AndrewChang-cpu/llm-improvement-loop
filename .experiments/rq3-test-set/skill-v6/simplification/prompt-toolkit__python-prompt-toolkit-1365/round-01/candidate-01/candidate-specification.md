Completer wrappers: deduplicating and conditional.

## API contracts
- `DeduplicateCompleter`: subclass of `Completer`; constructor parameter `completer`, stored as `self.completer`; overrides only `get_completions`, inheriting the async path.
- Duplicate key `text_if_applied`: text the document would contain after applying the completion, computed as before + completion.text + after, where before is document.text up to cursor_position + start_position and after is document.text from cursor_position.
- Per completion, in order: skip if text_if_applied equals document.text; else skip if already seen; else record and yield.
- Seen-set stores only text_if_applied strings, never Completion objects (their hash raises TypeError).
- `ConditionalCompleter`: subclass of `Completer`; constructor parameters `completer` and `filter` (FilterOrBool); stores `self.completer` and `self.filter` as `to_filter(filter)`.
- `ConditionalCompleter.get_completions` and `get_completions_async`: evaluate the filter when iteration starts; yield the wrapped completer's same-method completions if true, else nothing.
- `ConditionalCompleter.__repr__`: "ConditionalCompleter(%r, filter=%r)" with the wrapped completer and the filter.
- `merge_completers`: parameters `completers` (Sequence of Completer) and `deduplicate` (bool, default False); return annotation `Completer`.
- `deduplicate=False`: returns the unwrapped `_MergedCompleter` over `completers`.
- `deduplicate=True`: returns `DeduplicateCompleter` wrapping `_MergedCompleter` over `completers`; deduplication spans all sub-completers.

## Implementation constraints
- Reuse `_MergedCompleter`; add no parallel merging path; change no existing class, including `Completion`'s `__eq__` and `__hash__`.
- In base.py, import `FilterOrBool` and `to_filter` from `prompt_toolkit.filters` between the `eventloop` and `formatted_text` imports.
- In `merge_completers`, import `DeduplicateCompleter` inside the `deduplicate` branch only, not at module top.

## Module architecture
- New `prompt_toolkit/completion/deduplicate.py`: `__all__` lists only "DeduplicateCompleter"; imports `Iterable` and `Set` from typing, `Document`, and `CompleteEvent`, `Completer`, `Completion` from `.base`.
- base.py: add `ConditionalCompleter` after `DynamicCompleter`, before `_MergedCompleter`; add "ConditionalCompleter" to `__all__` after "CompleteEvent".
- `completion/__init__.py`: import `ConditionalCompleter` from `.base` after `Completion`, and `DeduplicateCompleter` from `.deduplicate` between the `.base` and `.filesystem` imports. In `__all__`, add "ConditionalCompleter" after "CompleteEvent", and append "# Deduplicate" with "DeduplicateCompleter" last.

## Documentation
- Docstrings: `DeduplicateCompleter` keeps the first of each group of completions with the same document text when applied; `ConditionalCompleter` documents `completer` and `filter` as `:param` entries; `merge_completers` documents `deduplicate`, where True wraps the result in `DeduplicateCompleter`.

## Test requirements
- Add `test_deduplicate_completer` at the end of tests/test_completion.py; change no existing test.
- Add `DeduplicateCompleter` after `CompleteEvent` and `merge_completers` after `WordCompleter` to the existing top-level import from `prompt_toolkit.completion`; no function-local import.
- Use two WordCompleters, hello, world, abc, def and xyz, xyz, abc, def; call `merge_completers` on them with `deduplicate` as a keyword, an empty `Document`, and `CompleteEvent()`.
- Assert 8 completions for `deduplicate=False` and 5 for `deduplicate=True`.
