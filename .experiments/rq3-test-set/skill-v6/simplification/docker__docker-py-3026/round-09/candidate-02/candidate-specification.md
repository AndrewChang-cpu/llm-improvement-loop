Image.remove: remove image

## API contracts
- Call `self.client.api.remove_image`: `self.id` positional, `force`, `noprune` keyword-only, default `False`; no `*args`/`**kwargs`; return result.
- Docstring `Remove this image.`, raises `:py:class:`docker.errors.APIError``.
- `force (bool)`: force removal; `noprune (bool)`: keep untagged parents.
- Edit only `docker/models/images.py` and `tests/unit/models_images_test.py`; add after `history`.
- Flake8 clean; one argument per line, trailing commas.

## Test requirements
- Add `test_remove` to `ImageTest`: `client.images.get(FAKE_IMAGE_ID).remove()` passes `FAKE_IMAGE_ID`, `force=False`, `noprune=False` to `remove_image`.
