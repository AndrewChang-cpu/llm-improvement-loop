## API contracts
`Image.remove` calls `self.client.api.remove_image` with `self.id` positional and `force`, `noprune` keyword (default `False`), returning result. Docstring `Remove this image.`
Edit only `docker/models/images.py` and `tests/unit/models_images_test.py`.
## Test requirements
`test_remove`: `client.images.get(FAKE_IMAGE_ID).remove()` expects `remove_image`: `FAKE_IMAGE_ID`, `force=False`, `noprune=False`.
