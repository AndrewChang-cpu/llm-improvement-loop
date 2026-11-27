Image.remove: remove image

## API contracts
- Instance method; `force`, `noprune` default `False`.
- Call `self.client.api.remove_image` with `self.id` positionally and `force`, `noprune` by keyword; no `*args`/`**kwargs`.
- Return the result; propagate `docker.errors.APIError`.
- Flake8 clean; one argument per line.
- Edit only `docker/models/images.py` and `tests/unit/models_images_test.py`, adding after `history`.
- Docstring: `Remove this image.`; no Returns section.
- Args: `force (bool): Force removal`; `noprune (bool): Do not delete untagged parents`.

## Test requirements
- Add `test_remove` to `ImageTest` between `test_history` and `test_save`.
- Call `client.images.get(FAKE_IMAGE_ID).remove()`; assert `remove_image` receives `FAKE_IMAGE_ID`, `force=False`, `noprune=False`.
