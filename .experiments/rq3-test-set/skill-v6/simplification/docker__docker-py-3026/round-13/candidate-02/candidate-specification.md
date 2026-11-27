## API contracts
Call `self.client.api.remove_image`: `self.id` positional; `force`, `noprune` keyword (default `False`); return result.
Docstring `Remove this image.`; raises `docker.errors.APIError`.
`noprune`: keep untagged parents.
Edit only `docker/models/images.py` and `tests/unit/models_images_test.py`; after `history`.

## Test requirements
`client.images.get(FAKE_IMAGE_ID).remove()` expects `remove_image`: `FAKE_IMAGE_ID`, `force=False`, `noprune=False`.
