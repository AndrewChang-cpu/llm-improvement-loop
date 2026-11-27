Image.remove

## API contracts
Call `self.client.api.remove_image`: `self.id` positional; `force`, `noprune` keyword (default `False`); return result.
Docstring `Remove this image.`; no Returns section; raises `docker.errors.APIError`.
`force (bool)`: force removal; `noprune (bool)`: do not delete untagged parents.
Edit only `docker/models/images.py` and `tests/unit/models_images_test.py`; add after `history`.
Flake8 clean; multi-line calls.

## Test requirements
`test_remove` in `ImageTest`: `client.images.get(FAKE_IMAGE_ID).remove()` expects `remove_image` with `FAKE_IMAGE_ID`, `force=False`, `noprune=False`.
