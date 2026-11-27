Image.remove: remove image

## API contracts
- Call `self.client.api.remove_image`: `self.id` positional; `force`, `noprune` keyword, default `False`; no `*args`/`**kwargs`; return result.
- Docstring `Remove this image.`; no Returns section.
- Args: `force (bool): Force removal`; `noprune (bool): Do not delete untagged parents`.
- Raises `:py:class:`docker.errors.APIError``.
- Edit only `docker/models/images.py` and `tests/unit/models_images_test.py`; add after `history`.
- Flake8 clean; one argument per line, trailing commas.

## Test requirements
- Add `test_remove` to `ImageTest`.
- Test `client.images.get(FAKE_IMAGE_ID).remove()`; assert `remove_image` receives `FAKE_IMAGE_ID`, `force=False`, `noprune=False`.
