Image.remove

## API contracts
- Call `self.client.api.remove_image` with positional `self.id` and keyword `force`, `noprune` (default `False`); return result.
- Docstring `Remove this image.`; raises `:py:class:`docker.errors.APIError``.
- `force (bool): Force removal`; `noprune (bool): Skip deleting untagged parents`.
- Edit only `docker/models/images.py` and `tests/unit/models_images_test.py`; add after `history`; flake8 clean, multi-line calls.

## Test requirements
- `test_remove` calls `client.images.get(FAKE_IMAGE_ID).remove()`, expecting `remove_image`: `FAKE_IMAGE_ID`, `force=False`, `noprune=False`.
