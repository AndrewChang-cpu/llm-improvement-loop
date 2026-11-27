Image.remove: remove this image through the client API

## API contracts
- `Image.remove` takes `force` then `noprune`, in that order, and no other parameters.
- Both default to `False`, positionally or by keyword.
- Call `self.client.api.remove_image` with `self.id` positionally and `force`, `noprune` by keyword.
- Return its result unchanged. Let `docker.errors.APIError` propagate.

## Implementation constraints
- Delegate only through `self.client.api`, as `history` does.
- Do not modify `ImageCollection.remove` or `APIClient.remove_image`.
- Add no imports. Pass flake8 at default line length 79.
- End the multi-line `remove_image` call with a trailing comma.

## Module architecture
- Change only `docker/models/images.py` and `tests/unit/models_images_test.py`.
- Add the method to `Image` directly after `history`.

## Documentation
- Summary: `Remove this image.`; no Returns section.
- Args: `force (bool): Force removal of the image`; `noprune (bool): Do not delete untagged parents`.
- Raises: `:py:class:`docker.errors.APIError``, then indented `If the server returns an error.`

## Test requirements
- Add `test_remove` to class `ImageTest` between `test_history` and `test_save`; leave other tests unchanged.
- `test_remove`: get the image with `client.images.get(FAKE_IMAGE_ID)` and call `image.remove()` with no arguments.
- Assert `client.api.remove_image` was called with `FAKE_IMAGE_ID`, `force=False`, `noprune=False`, one argument per line, with a trailing comma.
