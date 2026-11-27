Image.remove: remove this image

## API contracts
- Instance method; `force` then `noprune`, both booleans defaulting to `False`.
- Call `self.client.api.remove_image` with `self.id` positionally and `force`, `noprune` as keywords.
- Return the result unchanged; propagate `docker.errors.APIError`.

## Implementation constraints
- Delegate only through `self.client.api`, like `history`. Add no imports. Keep flake8 clean (line length 79); use a trailing comma after `noprune=noprune`.

## Module architecture
- Change only `docker/models/images.py` and `tests/unit/models_images_test.py`; add after `history`.

## Documentation
- Summary: `Remove this image.` No Returns section.
- Args: `force (bool): Force removal`; `noprune (bool): Do not delete untagged parents`.
- Raises: `:py:class:`docker.errors.APIError``, then indented `If the server returns an error.`

## Test requirements
- Add `test_remove` to `ImageTest` between `test_history` and `test_save`; change no other tests.
- Call `image.remove()` on `client.images.get(FAKE_IMAGE_ID)`; assert `client.api.remove_image` received `FAKE_IMAGE_ID`, `force=False`, `noprune=False`, one argument per line, trailing comma.
