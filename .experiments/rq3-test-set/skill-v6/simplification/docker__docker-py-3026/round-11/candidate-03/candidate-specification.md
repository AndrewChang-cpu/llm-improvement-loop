## API contracts
`Image.remove` takes keywords `force` and `noprune`, default `False`. Call `self.client.api.remove_image` with positional `self.id`, keyword options, returning the result. Docstring `Remove this image.`; raises `docker.errors.APIError`. `force`: force removal; `noprune`: keep untagged parents. Edit `docker/models/images.py` and `tests/unit/models_images_test.py` only, after `history`. Flake8 clean.

## Test requirements
`ImageTest.test_remove` expects `remove_image` with `FAKE_IMAGE_ID`, `force=False`, `noprune=False`.
