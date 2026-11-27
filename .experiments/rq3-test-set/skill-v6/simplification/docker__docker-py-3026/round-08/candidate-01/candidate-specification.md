Image.remove: remove this image

## API contracts
- Instance method; `force`, `noprune` default `False`.
- Call `self.client.api.remove_image`: `self.id` positional; `force`, `noprune` keyword; no `*args`/`**kwargs`.
- Return the result; docstring `Remove this image.`, no Returns section.
- Args: `force (bool): Force removal`; `noprune (bool): Keep untagged parents`.
- Raises `:py:class:`docker.errors.APIError``.
- Change only `docker/models/images.py` and `tests/unit/models_images_test.py`; add after `history`.
- Flake8 clean; one argument per line, trailing commas.

## Test requirements
- Add `test_remove` to `ImageTest` after `test_history`.
- Assert `image.remove()` on `client.images.get(FAKE_IMAGE_ID)` calls `remove_image` with `FAKE_IMAGE_ID`, `force=False`, `noprune=False`.
