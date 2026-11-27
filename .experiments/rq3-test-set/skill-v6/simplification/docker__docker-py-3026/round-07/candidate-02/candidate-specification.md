Image.remove: remove this image

## API contracts
- Instance method; `force` and `noprune` default `False`.
- Call `self.client.api.remove_image` with `self.id` positionally and `force`, `noprune` by keyword.
- Return the result; propagate errors.
- Docstring `Remove this image.`, no Returns section.
- `force (bool)`: force removal; `noprune (bool)`: do not delete untagged parents.

## Implementation constraints
- Change only `docker/models/images.py` and `tests/unit/models_images_test.py`; place after `history`.
- Flake8 clean: one argument per line, trailing commas.

## Test requirements
- Add `test_remove` to `ImageTest` between `test_history` and `test_save`.
- Call `image.remove()` on `client.images.get(FAKE_IMAGE_ID)`; assert `remove_image` receives `FAKE_IMAGE_ID`, `force=False`, `noprune=False`.
