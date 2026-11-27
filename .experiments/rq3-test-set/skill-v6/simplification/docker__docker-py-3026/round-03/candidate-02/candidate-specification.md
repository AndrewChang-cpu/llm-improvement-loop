Image.remove: remove this image through the client API

## API contracts
- `Image.remove` is an instance method with boolean parameters `force` then `noprune`, both defaulting to `False`; no others.
- Pass `self.id` positionally and `force` and `noprune` by keyword to `self.client.api.remove_image`; no `*args` or `**kwargs`.
- Return the result unchanged. Let `docker.errors.APIError` propagate.

## Implementation constraints
- Delegate only via `self.client.api`, like `history`.
- Add no imports; pass flake8 at line length 79, with a trailing comma after `noprune=noprune`.

## Module architecture
- Change only `docker/models/images.py` and `tests/unit/models_images_test.py`; add the method after `history`.

## Documentation
- Summary: `Remove this image.`; no Returns section.
- Args: `force (bool): Force removal of the image`; `noprune (bool): Do not delete untagged parents`.
- Raises: `:py:class:`docker.errors.APIError``, then indented `If the server returns an error.`

## Test requirements
- Add `test_remove` to `ImageTest` between `test_history` and `test_save`; change no other tests.
- Call `image.remove()` on `client.images.get(FAKE_IMAGE_ID)`.
- Assert `remove_image` received `FAKE_IMAGE_ID`, `force=False`, `noprune=False`, one argument per line with a trailing comma.
