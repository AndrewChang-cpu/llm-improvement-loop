## API contracts
Call `self.client.api.remove_image`: `self.id` positional; `force`, `noprune` keyword (default `False`); return result.
Docstring `Remove this image.`; raises `docker.errors.APIError`.
After `history` in `docker/models/images.py`; flake8 clean.
## Test requirements
`test_remove`: `client.images.get(FAKE_IMAGE_ID).remove()` expects `remove_image`: `FAKE_IMAGE_ID`, `force=False`, `noprune=False`.
