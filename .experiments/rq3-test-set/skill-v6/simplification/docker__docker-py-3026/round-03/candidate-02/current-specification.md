Image.remove: remove this image through the client API

## API contracts
- `Image.remove` is an instance method with parameters `force` then `noprune`, in that order, and no others. Both are booleans defaulting to `False`.
- Call `self.client.api.remove_image` with `self.id` positionally and `force` and `noprune` as keywords. Use no `*args` or `**kwargs`.
- Return the result unchanged. Let `docker.errors.APIError` propagate.

## Implementation constraints
- Delegate only through `self.client.api`, as `history` does.
- Add no imports. Pass flake8 at line length 79.
- Format the multi-line `remove_image` call with a trailing comma after `noprune=noprune`.

## Module architecture
- Change only `docker/models/images.py` and `tests/unit/models_images_test.py`.
- Add the method to class `Image` after `history`.

## Documentation
- Summary: `Remove this image.`; no Returns section.
- Args: `force (bool): Force removal of the image`; `noprune (bool): Do not delete untagged parents`.
- Raises: `:py:class:`docker.errors.APIError``, then indented `If the server returns an error.`

## Test requirements
- Add `test_remove` to `ImageTest` between `test_history` and `test_save`; change no other tests.
- Call `image.remove()` with no arguments on `client.images.get(FAKE_IMAGE_ID)`.
- Assert `client.api.remove_image` was called with `FAKE_IMAGE_ID`, `force=False`, `noprune=False`, one argument per line, with a trailing comma after `noprune=False`.
