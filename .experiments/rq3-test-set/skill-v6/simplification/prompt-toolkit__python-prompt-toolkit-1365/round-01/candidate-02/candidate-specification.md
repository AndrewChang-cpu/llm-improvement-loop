## API contracts
- `DeduplicateCompleter`: subclass of `Completer` with constructor parameter `completer`, stored as `self.completer`. Override only `get_completions`; the async path is inherited.
- Duplicate key `text_if_applied` is the document text after applying the completion (pseudocode: before + completion.text + after; before = document.text up to cursor_position + start_position; after = document.text from cursor_position).
- For each completion, in order: skip if text_if_applied equals document.text; otherwise skip if already seen; otherwise record and yield.
- The seen-set holds only text_if_applied strings. Never store or hash `Completion` objects, since `Completion.__hash__` raises TypeError (`display` is a list).
- `ConditionalCompleter`: subclass of `Completer` with parameters `completer` and `filter` (FilterOrBool); stores `self.completer` and `self.filter` as `to_filter(filter)`.
- `get_completions` and `get_completions_async`: when iteration starts, evaluate the filter; if true, yield the wrapped completer's completions from the same method, otherwise nothing.
- `__repr__`: "ConditionalCompleter(%r, filter=%r)" with the wrapped completer and the filter.
- `merge_completers`: parameters `completers` (Sequence of Completer) and `deduplicate` (bool, default False); returns `Completer`. When False, return an unwrapped `_MergedCompleter` over `completers`. When True, return a `DeduplicateCompleter` wrapping a `_MergedCompleter`, spanning all sub-completers.

## Implementation constraints
- Change no existing class, including `Completion`'s `__eq__` and `__hash__`.
- In base.py, import `FilterOrBool` and `to_filter` from `prompt_toolkit.filters` between the `eventloop` and `formatted_text` imports.
- In `merge_completers`, import `DeduplicateCompleter` only inside the `deduplicate` branch.
- Reuse `_MergedCompleter`; add no parallel path.

## Module architecture
- New `prompt_toolkit/completion/deduplicate.py`: `__all__` lists only "DeduplicateCompleter"; imports `Iterable` and `Set` from typing and `Document`, `CompleteEvent`, `Completer`, `Completion` from `.base`.
- base.py: add `ConditionalCompleter` after `DynamicCompleter`, before `_MergedCompleter`; add it to `__all__` after "CompleteEvent". Omit DeduplicateCompleter there.
- `completion/__init__.py`: add `ConditionalCompleter` to the `.base` imports after `Completion`; import `DeduplicateCompleter` from `.deduplicate` between the `.base` and `.filesystem` imports. Add "ConditionalCompleter" to `__all__` after "CompleteEvent"; append `# Deduplicate` and "DeduplicateCompleter" at the end.

## Documentation
- `DeduplicateCompleter` docstring: removes duplicates, keeping the first of each; duplicates give the same document text when applied.
- `ConditionalCompleter` docstring: describe the filter behavior, with `:param completer:` and `:param filter:`.
- `merge_completers` docstring: keep the summary; add `:param deduplicate:` saying True wraps the result in `DeduplicateCompleter`.

## Test requirements
- Add `test_deduplicate_completer` at the end of tests/test_completion.py; change no existing test.
- Add `DeduplicateCompleter` (after `CompleteEvent`) and `merge_completers` (after `WordCompleter`) to the top-level `from prompt_toolkit.completion import (...)` list; no local import.
- Call `merge_completers` on `WordCompleter(["hello", "world", "abc", "def"])` and `WordCompleter(["xyz", "xyz", "abc", "def"])`, passing `deduplicate` as a keyword, with an empty `Document` and `CompleteEvent()`.
- Assert 8 completions for `deduplicate=False` and 5 for `deduplicate=True`.
