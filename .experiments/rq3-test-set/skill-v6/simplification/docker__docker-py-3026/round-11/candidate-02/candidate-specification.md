Image.remove

## API contracts
Call `self.client.api.remove_image` with `self.id` positional and `force`, `noprune` keywords (default `False`); return result.
Docstring `Remove this image.`; no Returns section; raises `docker.errors.APIError`.
`force` forces removal; `noprune` keeps untagged parents.
Edit only `docker/models/images.py` and `tests/unit/models_images_test.py`; add after `history`.
Flake8 clean.

## Test requirements
`ImageTest.test_remove`: `client.images.get(FAKE_IMAGE_ID).remove()` expects `remove_image(FAKE_IMAGE_ID, force=False, noprune=False)`.
