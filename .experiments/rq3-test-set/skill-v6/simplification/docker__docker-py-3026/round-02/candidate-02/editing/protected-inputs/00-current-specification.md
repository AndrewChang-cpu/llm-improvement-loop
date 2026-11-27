Image.remove: remove this image through the client API

## API contracts
- `Image.remove` is an instance method with parameters `force` then `noprune`, in that order, and no others. No `*args` or `**kwargs`.
- Both are booleans defaulting to `False`, accepted positionally or by keyword.
- Always call `self.client.api.remove_image` with `self.id` as the first positional argument and `force` and `noprune` as keyword arguments.
- Return its result unchanged. Let `docker.errors.APIError` propagate.

## Implementation constraints
- Delegate only through `self.client.api`, as `history` does.
- Leave `ImageCollection.remove` and `APIClient.remove_image` unchanged; `ImageCollection.remove`'s `*args`/`**kwargs` is not a precedent.
- Add no imports. Pass flake8 at default line length 79.
- The multi-line `remove_image` call ends with a trailing comma after `noprune=noprune`.

## Module architecture
- Change only `docker/models/images.py` and `tests/unit/models_images_test.py`.
- Add the method to class `Image` directly after `history`.

## Documentation
- Summary: `Remove this image.`; no Returns section.
- Args: `force (bool): Force removal of the image`; `noprune (bool): Do not delete untagged parents`.
- Raises: `:py:class:`docker.errors.APIError``, then indented `If the server returns an error.`

## Test requirements
- Add `test_remove` to class `ImageTest` after `test_history` and before `test_save`. Leave all existing tests unchanged.
- `test_remove`: get the image with `client.images.get(FAKE_IMAGE_ID)`, call `image.remove()` with no arguments.
- Assert `client.api.remove_image` was called with `FAKE_IMAGE_ID`, `force=False`, `noprune=False`, one argument per line, with a trailing comma after `noprune=False`.
