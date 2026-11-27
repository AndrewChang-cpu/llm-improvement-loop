## API contracts
- Add `remove` to `Image`: `force` and `noprune`, default False.
- Return the result of `self.client.api.remove_image`, passing `self.id` positionally and flags as keywords.
- Docstring: `Remove this image.`; flag descriptions `Force removal`, `Do not delete untagged parents`; raises `APIError`.
- Edit `docker/models/images.py` and `tests/unit/models_images_test.py`; flake8 clean.

## Test requirements
- `test_remove` in `ImageTest` calls `client.images.get(FAKE_IMAGE_ID).remove()`, expecting `remove_image` with `FAKE_IMAGE_ID`, `force=False`, `noprune=False`.
