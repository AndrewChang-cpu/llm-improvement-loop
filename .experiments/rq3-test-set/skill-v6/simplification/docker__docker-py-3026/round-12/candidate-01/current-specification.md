Image.remove

## API contracts
Call `self.client.api.remove_image`: `self.id` positional; `force`, `noprune` keyword (default `False`); return result.
Docstring `Remove this image.`; raises `docker.errors.APIError`.
`force (bool)`; `noprune (bool)`: skip deleting untagged parents.
Edit only `docker/models/images.py` and `tests/unit/models_images_test.py`; add after `history`.
Flake8 clean; multi-line calls.

## Test requirements
`test_remove`: `client.images.get(FAKE_IMAGE_ID).remove()` expects `remove_image` with `FAKE_IMAGE_ID`, `force=False`, `noprune=False`.
