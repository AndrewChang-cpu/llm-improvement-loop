## API contracts
Add `Image.remove` after `history`. `force` and `noprune` default False. Calls `self.client.api.remove_image` with `self.id` positional and flags as keywords, returning result. Docstring `Remove this image.` Raises `docker.errors.APIError`.
Edit only `docker/models/images.py` and `tests/unit/models_images_test.py`; Flake8 clean.

## Test requirements
`client.images.get(FAKE_IMAGE_ID).remove()` expects `remove_image` with `FAKE_IMAGE_ID`, `force=False`, `noprune=False`.
