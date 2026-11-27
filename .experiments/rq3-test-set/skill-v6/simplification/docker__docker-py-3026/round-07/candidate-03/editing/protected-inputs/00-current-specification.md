Image.remove: remove this image

## API contracts
- Instance method; `force`, `noprune` default `False`.
- Call `self.client.api.remove_image` with `self.id` positionally, `force` and `noprune` by keyword; no `*args`/`**kwargs`.
- Return the result; propagate errors.
- Keep flake8 clean; one argument per line, trailing commas.
- Change only `docker/models/images.py` and `tests/unit/models_images_test.py`; add it after `history`.
- Docstring: `Remove this image.`; no Returns section.
- Args: `force (bool): Force removal`; `noprune (bool): Do not delete untagged parents`.
- Raises `:py:class:`docker.errors.APIError`` on server error.

## Test requirements
- Add `test_remove` to `ImageTest` between `test_history` and `test_save`.
- Call `image.remove()` on `client.images.get(FAKE_IMAGE_ID)`; assert `remove_image` args: `FAKE_IMAGE_ID`, `force=False`, `noprune=False`.
