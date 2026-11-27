Image.remove

## API contracts
Call `self.client.api.remove_image` with `self.id`, `force`, `noprune` (default `False`); return result.
Docstring `Remove this image.`; raises `docker.errors.APIError`.
`noprune` skips removing untagged parents.
Edit only `docker/models/images.py` and `tests/unit/models_images_test.py`; add after `history`.
Flake8 clean; multi-line calls.

## Test requirements
`test_remove`: `client.images.get(FAKE_IMAGE_ID).remove()` expects `remove_image`: `FAKE_IMAGE_ID`, `force=False`, `noprune=False`.
